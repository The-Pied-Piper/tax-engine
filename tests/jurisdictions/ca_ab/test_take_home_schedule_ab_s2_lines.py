"""Schedule AB(S2) (CRA 5009-s2-25e.txt, 2025), one step per printed line, real parts.

Form text: "Line 4: Add lines 1 to 3."; "Line 5: ... divided by 8%"; "Line 9: Add lines 6 to 8.";
"Line 10 and line 59120: Line 5 minus line 9 (if negative, enter "0")"; "Line 11: Line 4 minus
line 10 (if negative, enter "0") Enter this amount on line 58640 of your Form AB428."; line 2 is
"(maximum $1,719)". The first test pins the shape of every line part (the part files
`schedule_ab_s2_line_N.yaml`, line 2's maximum in `schedule_ab_s2_line_2_maximum.yaml`); the rest
compose every `schedule_ab_s2*.yaml` part under a test-local header and type in the spouse's
figures. The capabilities themselves (the line 5 threshold, the sums, the floors, the bound check)
are covered by their core tests, so only the wiring is pinned here.

Hand-derived figures, line 1 3,000, line 2 1,719 (the maximum, allowed), line 3 2,000, so line 4
is 3,000 + 1,719 + 2,000 = 6,719; lines 6, 7 and 8 are 8,000, 1,000 and 500, so line 9 is 9,500.
Case A: taxable income 12,000 (at most 60,000), line 5 = 12,000, line 10 = 12,000 - 9,500 = 2,500,
line 11 = 6,719 - 2,500 = 4,219. Case B: taxable income 80,000 (over 60,000) with line 8 or 15 of
7,300, line 5 = 7,300 / 0.08 = 91,250, line 10 = 91,250 - 9,500 = 81,750, line 11 = 6,719 - 81,750
floored at 0 = 0. Case C: taxable income 5,000, line 5 = 5,000, line 10 = 5,000 - 9,500 floored
at 0 = 0, line 11 = 6,719 - 0 = 6,719.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_ab
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_ab.support import (
    alberta_capabilities,
    alberta_kinds,
    alberta_packages,
    alberta_parameter_parsers,
    alberta_units,
)

D = Decimal
PARTS = Path(tax_engine.jurisdictions.ca_ab.__file__).parent / "manifests" / "2025"
S2 = "ca-ab/schedule_ab_s2_"
HEADER = dedent("""\
    jurisdiction: CA-AB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
CENT = "ca-ab/cent_rounding"


def _sum(line: str, parts: list[str], output: str) -> dict[str, Any]:
    return {
        "name": "core/sum",
        "reference": line,
        "unit": "ca/cad",
        "params": {"rounding": CENT},
        "consumes": {"parts": parts},
        "produces": {"output": S2 + output},
    }


def _difference(line: str, amount: str, less: str, output: str) -> dict[str, Any]:
    return {
        "name": "core/subtract_not_below_zero",
        "reference": line,
        "unit": "ca/cad",
        "params": {"rounding": CENT},
        "consumes": {"amount": S2 + amount, "less": S2 + less},
        "produces": {"output": S2 + output},
    }


STEPS = {
    "schedule_ab_s2_line_1.yaml": _sum("1", [S2 + "age_amount_line_1_input"], "age_amount_line_1"),
    "schedule_ab_s2_line_2_maximum.yaml": {
        "name": "core/credit_amount",
        "unit": "ca/cad",
        "params": {"amount": S2 + "pension_income_amount_maximum"},
        "produces": {"output": S2 + "pension_income_amount_maximum"},
    },
    "schedule_ab_s2_line_2.yaml": {
        "name": "core/at_most",
        "reference": "2",
        "unit": "ca/cad",
        "consumes": {
            "amount": S2 + "pension_income_amount_line_2_input",
            "bound": S2 + "pension_income_amount_maximum",
        },
        "produces": {"output": S2 + "pension_income_amount_line_2"},
    },
    "schedule_ab_s2_line_3.yaml": _sum(
        "3", [S2 + "disability_amount_line_3_input"], "disability_amount_line_3"
    ),
    "schedule_ab_s2_line_4.yaml": _sum(
        "4",
        [
            S2 + "age_amount_line_1",
            S2 + "pension_income_amount_line_2",
            S2 + "disability_amount_line_3",
        ],
        "amounts_line_4",
    ),
    "schedule_ab_s2_line_5.yaml": {
        "name": "ca/amount_or_divided_by_rate",
        "reference": "5",
        "unit": "ca/cad",
        "params": {"limit": S2 + "taxable_income_limit"},
        "consumes": {
            "amount": S2 + "taxable_income_line_5_input",
            "dividend": S2 + "ab428_tax_line_5_input",
        },
        "blank": {"amount": "compute", "dividend": "compute"},
        "produces": {"output": S2 + "taxable_income_line_5"},
    },
    "schedule_ab_s2_line_6.yaml": _sum("6", [S2 + "amount_line_6_input"], "amount_line_6"),
    "schedule_ab_s2_line_7.yaml": _sum("7", [S2 + "amount_line_7_input"], "amount_line_7"),
    "schedule_ab_s2_line_8.yaml": _sum("8", [S2 + "amount_line_8_input"], "amount_line_8"),
    "schedule_ab_s2_line_9.yaml": _sum(
        "9",
        [S2 + "amount_line_6", S2 + "amount_line_7", S2 + "amount_line_8"],
        "amounts_line_9",
    ),
    "schedule_ab_s2_line_10.yaml": _difference(
        "10", "taxable_income_line_5", "amounts_line_9", "adjusted_taxable_income_line_10"
    ),
    "schedule_ab_s2_line_11.yaml": _difference(
        "11", "amounts_line_4", "adjusted_taxable_income_line_10", "amounts_transferred_line_11"
    ),
}

# line 1, 2, 3, taxable income, line 8 or 15, lines 6, 7, 8; then lines 5, 10, 11.
GIVEN = ("3000", "1719", "2000")
SPOUSE = ("8000", "1000", "500")
CASES = [
    ("12000", "0", "12000", "2500", "4219"),
    ("80000", "7300", "91250", "81750", "0"),
    ("5000", "0", "5000", "0", "6719"),
]
INPUT_NAMES = (
    "age_amount_line_1",
    "pension_income_amount_line_2",
    "disability_amount_line_3",
    "taxable_income_line_5",
    "ab428_tax_line_5",
    "amount_line_6",
    "amount_line_7",
    "amount_line_8",
)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    for number, found in enumerate(sorted(PARTS.glob("schedule_ab_s2*.yaml")), start=1):
        (folder / f"{number:02d}_{found.name}").write_text(
            found.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**alberta_packages().roots(), Namespace("ca-ab"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, alberta_kinds(), alberta_units()),
        YamlParameterSource(
            alberta_packages().roots(), alberta_parameter_parsers(), alberta_units()
        ),
        alberta_capabilities(),
    )


def _sheet(tmp_path: Path, **figures: str) -> Worksheet:
    kinds = alberta_kinds()
    given = [Artifact(kinds.kind(f"{S2}{name}_input"), D(value)) for name, value in figures.items()]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ab/schedule_ab_s2"]
    return sheet


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = alberta_kinds().kind(S2 + name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


@pytest.mark.parametrize("file", STEPS)
def test_each_line_part_names_the_form_and_has_the_one_step_of_its_line(file: str) -> None:
    part = yaml.safe_load((PARTS / file).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-ab/schedule_ab_s2"}
    (step,) = part["capabilities"]
    assert {key: value for key, value in step.items() if key != "title"} == STEPS[file]


@pytest.mark.parametrize(("income", "tax", "line_5", "line_10", "line_11"), CASES)
def test_the_lines_follow_from_the_spouses_figures(
    tmp_path: Path, income: str, tax: str, line_5: str, line_10: str, line_11: str
) -> None:
    values = (*GIVEN, income, tax, *SPOUSE)
    sheet = _sheet(tmp_path, **dict(zip(INPUT_NAMES, values, strict=True)))

    assert _figure(sheet, "amounts_line_4") == D("6719")
    assert _figure(sheet, "amounts_line_9") == D("9500")
    assert _figure(sheet, "taxable_income_line_5") == D(line_5)
    assert _figure(sheet, "adjusted_taxable_income_line_10") == D(line_10)
    assert _figure(sheet, "amounts_transferred_line_11") == D(line_11)


def test_a_pension_income_amount_over_the_printed_maximum_is_refused_not_capped(
    tmp_path: Path,
) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(tmp_path, pension_income_amount_line_2="1719.01")


def test_a_request_with_no_figures_has_line_11_of_0(tmp_path: Path) -> None:
    assert _figure(_sheet(tmp_path), "amounts_transferred_line_11") == D("0")


@pytest.mark.parametrize(
    ("figures", "left_out"),
    [
        # Over 60,000 with their AB428 line 8 or 15 left out: the transfer must not be overstated.
        ({"taxable_income_line_5": "80000"}, "ab428_tax_line_5_input"),
        # Their line 26000 left out with the AB428 figure given: which branch is unknown.
        ({"ab428_tax_line_5": "7300"}, "taxable_income_line_5_input"),
    ],
)
def test_line_5_refuses_the_missing_figure_the_form_needs(
    tmp_path: Path, figures: dict[str, str], left_out: str
) -> None:
    with pytest.raises(BlankNotAllowedError, match=left_out):
        _sheet(tmp_path, **figures)
