"""AB428 (2025) line 23, the amount for an eligible dependant.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 23 and line 58160: Line 21 minus line 22 (if
negative, enter "0") =". The form prints no maximum, so line 23 is line 21 less line 22, not below
0. A blank line 22 (no dependant net income) is no claim, so line 23 is blank.

Hand-computed: net income 0 gives 22,323.00; 5,000.00 gives 17,323.00; 22,323.00 and more gives
0.00; a loss of 500.00 gives 22,823.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ab.catalog import AB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_ab.conftest import TakeHomeService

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
    "ab428_line_18.yaml",
    "ab428_line_19.yaml",
    "ab428_line_20.yaml",
    "ab428_line_21.yaml",
    "ab428_line_22.yaml",
    "ab428_line_23.yaml",
    "ab428_line_23_claim_check.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-AB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-ab/ab428_credits
      required: true
      exports:
        - ca-ab/ab428_eligible_dependant_amount_line_23
        - ca-ab/ab428_eligible_dependant_amount_allowed
        - ca-ab/ab428_spouse_amount_claimed
    """)


def line_23(
    take_home_service: TakeHomeService, dependant: str | None, partner: str | None = None
) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        kinds = artifact_kinds()
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
        # A filer who had a partner claims the dependant only if not living with them.
        given.append(Artifact(kinds.kind("ca/partner_lived_with_supported_or_supported_by"), 0))
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ab/ab428_credits"]
    artifact = sheet.get(AB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "22323.00"),
        ("5000", "17323.00"),
        ("22323", "0.00"),
        ("30000", "0.00"),
        ("-500", "22323.00"),
    ],
)
def test_line_23_is_line_21_less_line_22_not_below_zero(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_23(take_home_service, dependant) == D(amount)


def test_line_23_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_23(take_home_service, None) is None


@pytest.mark.parametrize("partner", ["17000", "0", "-100"])
def test_line_23_beside_a_line_20_amount_is_refused(
    take_home_service: TakeHomeService, partner: str
) -> None:
    with pytest.raises(InputBelowBoundError, match="ab428_eligible_dependant_claim_allowed"):
        line_23(take_home_service, "17000", partner=partner)


def test_line_23_of_nothing_beside_a_line_20_amount_is_allowed(
    take_home_service: TakeHomeService,
) -> None:
    assert line_23(take_home_service, "22323", partner="17000") == D("0.00")


@pytest.mark.parametrize(("partner", "allowed"), [("22322.99", False), ("22323", True)])
def test_the_partner_base_is_where_line_20_stops_blocking_line_23(
    take_home_service: TakeHomeService, partner: str, allowed: bool
) -> None:
    if allowed:
        assert line_23(take_home_service, "10000", partner=partner) == D("12323.00")
    else:
        with pytest.raises(InputBelowBoundError):
            line_23(take_home_service, "10000", partner=partner)
