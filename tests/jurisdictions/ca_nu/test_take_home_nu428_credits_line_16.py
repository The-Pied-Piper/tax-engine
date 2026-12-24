"""NU428 (2025) line 16, the amount for an eligible dependant.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") =". The form prints no maximum, so line 16 is line 14 less line 15, not below
0. A blank line 15 (no dependant net income) is no claim, so line 16 is blank.

Hand-computed: net income 0 gives 19,274.00; 5,000.00 gives 14,274.00; 19,274.00 and more gives
0.00; a loss of 500.00 gives 19,774.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nu.catalog import NU428_ELIGIBLE_DEPENDANT_AMOUNT_COPIED_LINE_16
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.conftest import NUNAVUT_PARTS, TakeHomeService

D = Decimal
PARTS = (
    *form_part_names(
        "schedule_5",
        "schedule_8",
        "t2204",
        "t1_employment_income",
        "t1_taxable_income",
        "t1_lines_copied_by_provinces",
        "schedule_9",
    ),
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NU
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nu/nu428_credits
      required: true
      exports:
        - ca-nu/nu428_eligible_dependant_amount_copied_line_16
    """)


def line_16(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nu/nu428_credits"]
    artifact = sheet.get(NU428_ELIGIBLE_DEPENDANT_AMOUNT_COPIED_LINE_16)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "19274.00"),
        ("5000", "14274.00"),
        ("19274", "0.00"),
        ("30000", "0.00"),
        ("-500", "19774.00"),
    ],
)
def test_line_16_is_line_11_less_line_12_not_below_zero(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_16(take_home_service, dependant) == D(amount)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, None) is None


def test_the_copy_is_one_titled_record_total_of_the_split_forms_line_16() -> None:
    part = yaml.safe_load(
        (NUNAVUT_PARTS / "nu428_credits_line_16_copy.yaml").read_text(encoding="utf-8")
    )

    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant, line 58160",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca-nu/nu428_eligible_dependant.nu428_eligible_dependant_amount_line_16"
            },
            "blank": {"records": {"ca-nu/nu428_eligible_dependant_amount_line_16": "pass_on"}},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_amount_copied_line_16"},
        }
    ]
