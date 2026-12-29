"""Schedule 7 (5000-S7, 2025) lines 1 to 20, the RRSP deduction, through the real engine.

Form text (5000-S7-25E): "Line 4 and line 24500: Line 2 plus line 3"; "Line 5: Line 1 plus line 4";
"Line 9: Line 7 plus line 8"; "Line 10: Line 6 minus line 9"; "Line 13: Line 11 minus line 12";
"Line 16: Line 14 minus line 15"; "Line 17: Enter whichever is less: amount from line 13 or
line 16."; "Line 19: Line 15 plus line 18"; "Line 20: Enter whichever is less: amount from line
10 or line 19." A blank deduction limit (line 11) reads as "the contributions fit" (Umar, 28 Dec
2026), and line 18 is the whole of line 17.

The figures are hand-computed from the printed lines (not a CRA example). With a limit of 20,000 and
contributions of 5,000 (line 2) and 1,500 (line 3) on 2,000 unused: line 5 is 8,500, line 10 is
8,500, line 13 is 20,000, line 16 is 8,500, line 17 is 8,500 and line 20 is 8,500.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_capabilities,
    nova_scotia_kinds,
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
    nova_scotia_units,
)

D = Decimal
HEADER = dedent("""\
    jurisdiction: CA-NS
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
UNUSED = "ca/unused_rrsp_contributions"
LINE_2 = "ca/rrsp_contributions_march_to_december"
LINE_3 = "ca/rrsp_contributions_january_to_march"
HBP = "ca/rrsp_hbp_repayment"
LLP = "ca/rrsp_llp_repayment"
LIMIT = "ca/rrsp_deduction_limit"
PRPP = "ca/rrsp_employer_prpp_contributions"
TRANSFERS = "ca/rrsp_transfers"
LINES = {
    "4": "ca/rrsp_contributions",
    "5": "ca/rrsp_total_contributions",
    "9": "ca/rrsp_hbp_llp_repayments",
    "10": "ca/rrsp_contributions_available",
    "13": "ca/rrsp_deduction_limit_after_prpp",
    "15": "ca/rrsp_transfers_line_15",
    "16": "ca/rrsp_contributions_after_transfers",
    "17": "ca/rrsp_deduction_maximum",
    "18": "ca/rrsp_amount_deducted",
    "19": "ca/rrsp_transfers_and_amount_deducted",
    "20": "ca/rrsp_deduction",
}
BASE = {UNUSED: "2000", LINE_2: "5000", LINE_3: "1500", LIMIT: "20000"}


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary manifest of a test header and the real Schedule 7 parts."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    for number, found in enumerate(form_parts("schedule_7"), start=1):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**nova_scotia_packages().roots(), Namespace("ca-ns"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nova_scotia_kinds(), nova_scotia_units()),
        YamlParameterSource(
            nova_scotia_packages().roots(),
            nova_scotia_parameter_parsers(),
            nova_scotia_units(),
        ),
        nova_scotia_capabilities(),
    )


def _lines(tmp_path: Path, answers: dict[str, str]) -> dict[str, Decimal | None]:
    """Each line's figure, None for a line left blank."""
    kinds = nova_scotia_kinds()
    given = tuple(Artifact(kinds.kind(name), D(value)) for name, value in answers.items())
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NS"), 2025, given)
    )
    (sheet,) = worksheets["ca/schedule_7"]
    found = {line: sheet.get(kinds.kind(name)) for line, name in LINES.items()}
    return {line: None if each.is_blank else D(each.value) for line, each in found.items()}


# answers, then lines 13, 16, 17 and 20 as strings (None is a blank line). Line 18 is line 17, or 0
# when that is negative.
CASES: list[tuple[dict[str, str], str | None, str, str, str]] = [
    # The limit is above the contributions: all 8,500 are deducted.
    (BASE, "20000.00", "8500.00", "8500.00", "8500.00"),
    # The limit is below them: line 17 and line 20 are the limit.
    ({**BASE, LIMIT: "6000"}, "6000.00", "8500.00", "6000.00", "6000.00"),
    # A blank limit reads as "the contributions fit": line 13 is blank, line 17 is line 16.
    ({k: v for k, v in BASE.items() if k != LIMIT}, None, "8500.00", "8500.00", "8500.00"),
    # An HBP and an LLP repayment of 1,000 and 500 take line 10 down to 7,000.
    ({**BASE, HBP: "1000", LLP: "500"}, "20000.00", "7000.00", "7000.00", "7000.00"),
    # Employer PRPP contributions of 3,000 lower line 13 to 17,000, still above line 16.
    ({**BASE, PRPP: "3000"}, "17000.00", "8500.00", "8500.00", "8500.00"),
    # A limit of 7,000 less PRPP of 3,000 is 4,000 on line 13, so 4,000 is deducted.
    ({**BASE, LIMIT: "7000", PRPP: "3000"}, "4000.00", "8500.00", "4000.00", "4000.00"),
    # Transfers of 2,500: line 16 is 6,000, line 19 is 2,500 + 6,000, and line 20 is line 10.
    ({**BASE, TRANSFERS: "2500"}, "20000.00", "6000.00", "6000.00", "8500.00"),
    # Transfers above line 14 make line 16 negative (-500.00); line 18 floors it at 0, line 19 is
    # the 9,000 of transfers, and line 20 is line 10.
    ({**BASE, TRANSFERS: "9000"}, "20000.00", "-500.00", "-500.00", "8500.00"),
    # A limit of 1,000 less PRPP of 3,000 is -2,000 on line 13, so line 17 is negative and nothing
    # is deducted: line 18 is 0, line 19 is 0 and line 20 is 0.
    ({**BASE, LIMIT: "1000", PRPP: "3000"}, "-2000.00", "8500.00", "-2000.00", "0.00"),
    # Nothing keyed in: every line is 0, and a blank limit leaves line 17 at line 16.
    ({}, None, "0.00", "0.00", "0.00"),
]


@pytest.mark.parametrize(("answers", "line_13", "line_16", "line_17", "line_20"), CASES)
def test_the_rrsp_deduction(
    tmp_path: Path,
    answers: dict[str, str],
    line_13: str | None,
    line_16: str,
    line_17: str,
    line_20: str,
) -> None:
    lines = _lines(tmp_path, answers)

    line_18 = None if line_17.startswith("-") else line_17
    expected = {"13": line_13, "16": line_16, "17": line_17, "20": line_20}
    assert lines["18"] == (D(line_18) if line_18 else D("0.00"))
    assert {line: lines[line] for line in expected} == {
        line: None if figure is None else D(figure) for line, figure in expected.items()
    }


def test_the_lines_from_the_first_case(tmp_path: Path) -> None:
    assert _lines(tmp_path, BASE) == {
        "4": D("6500.00"),
        "5": D("8500.00"),
        "9": D("0.00"),
        "10": D("8500.00"),
        "13": D("20000.00"),
        "15": D("0.00"),
        "16": D("8500.00"),
        "17": D("8500.00"),
        "18": D("8500.00"),
        "19": D("8500.00"),
        "20": D("8500.00"),
    }


def test_line_15_is_the_transfers_keyed_in(tmp_path: Path) -> None:
    assert _lines(tmp_path, {**BASE, TRANSFERS: "2500"})["15"] == D("2500.00")


def test_a_fraction_of_a_cent_is_refused(tmp_path: Path) -> None:
    with pytest.raises(SubCentAmountError):
        _lines(tmp_path, {LINE_2: "100.005"})
