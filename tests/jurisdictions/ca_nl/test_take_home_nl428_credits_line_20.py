"""NL428 (2025) lines 18 to 20, the spouse or common-law partner amount.

Form text (Form NL428, CRA 5001-c-25e.txt): "Line 18: Base amount 9,948.00" and "Line 20 and line
58120: Line 18 minus line 19 (if negative, enter "0") (maximum $9,043) =". Line 18 is the printed
base (`ca-nl/spouse_amount_base`), line 19 the partner's net income (Schedule 5 line 4, copied in
by its own part), and line 20 is line 18 less line 19, not below 0 and at most the printed
maximum (`ca-nl/spouse_amount_maximum`). A blank line 19 (no partner net income) is no claim, so
line 20 is blank.

Hand-computed: net income 0 gives 9,948.00 less 0, held at the maximum 9,043.00; 905.00 gives
9,043.00; 905.01 gives 9,042.99; 5,000.00 gives 4,948.00; 9,948.00 and more gives 0.00; a loss of
500.00 gives 9,043.00 at the maximum.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms they
read. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nl
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nl.catalog import (
    NL428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_20,
    NL428_SPOUSE_AMOUNT_LINE_20,
    SPOUSE_AMOUNT_BASE,
)
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nl.support import (
    newfoundland_capabilities,
    newfoundland_kinds,
    newfoundland_packages,
    newfoundland_parameter_parsers,
    newfoundland_units,
)

D = Decimal
PARTS = Path(tax_engine.jurisdictions.ca_nl.__file__).parent / "manifests" / "2025"
LINE_PARTS = tuple(PARTS / f"nl428_credits_line_{n}.yaml" for n in (18, 19, 20))
FORM = "ca-nl/nl428_credits"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
FEDERAL_FORMS = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
    "schedule_9",
)

HEADER = dedent("""\
    jurisdiction: CA-NL
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - ca-nl/nl428_spouse_amount_line_20
        - ca-nl/nl428_spouse_amount_before_maximum_line_20
        - ca-nl/spouse_amount_base
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    federal = [part for name in FEDERAL_FORMS for part in form_parts(name)]
    for number, part in enumerate(dict.fromkeys(federal)):
        (folder / f"00_{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    (folder / "01_form.yaml").write_text(FORM_PART, encoding="utf-8")
    for part in LINE_PARTS:
        (folder / f"02_{part.name}").write_text(part.read_text(encoding="utf-8"), encoding="utf-8")
    roots = {**newfoundland_packages().roots(), Namespace("ca-nl"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, newfoundland_kinds(), newfoundland_units()),
        YamlParameterSource(
            newfoundland_packages().roots(),
            newfoundland_parameter_parsers(),
            newfoundland_units(),
        ),
        newfoundland_capabilities(),
    )


def _sheet(tmp_path: Path, partner: str | None) -> Worksheet:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(newfoundland_kinds().kind(PARTNER), D(partner)))
        given.append(Artifact(newfoundland_kinds().kind(SPOUSE), 1))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NL"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    return sheet


def line_20(tmp_path: Path, partner: str | None) -> Decimal | None:
    artifact = _sheet(tmp_path, partner).get(NL428_SPOUSE_AMOUNT_LINE_20)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("partner", "amount"),
    [
        ("0", "9043.00"),
        ("-500", "9043.00"),
        ("905", "9043.00"),
        ("905.01", "9042.99"),
        ("5000", "4948.00"),
        ("9948", "0.00"),
        ("30000", "0.00"),
    ],
)
def test_line_20_is_line_18_less_line_19_not_below_0_and_at_most_9043(
    tmp_path: Path, partner: str, amount: str
) -> None:
    assert line_20(tmp_path, partner) == D(amount)


def test_the_floored_zero_is_not_negative_zero(tmp_path: Path) -> None:
    assert str(line_20(tmp_path, "9948")) == "0.00"


def test_line_20_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, None)

    assert sheet.get(SPOUSE_AMOUNT_BASE).value == D("9948.00")
    assert sheet.get(NL428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_20).is_blank
    assert sheet.get(NL428_SPOUSE_AMOUNT_LINE_20).is_blank
