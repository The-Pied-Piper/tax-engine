"""NT428 (2025) line 16, the amount for an eligible dependant.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") =". The form prints no maximum, so line 16 is line 14 less line 15, not below
0. A blank line 15 (no dependant net income) is no claim, so line 16 is blank. An amount on line 13
and on line 16 together is refused (the rule of Schedule 5 line 30400, on the territorial pair).

Hand-computed: net income 0 gives 17,842.00; 5,000.00 gives 12,842.00; 17,842.00 and more gives
0.00; a loss of 500.00 gives 18,342.00.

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
from tax_engine.jurisdictions.ca_nt.catalog import NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService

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
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
    "nt428_credits_line_16_claim_check.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nt/nt428_credits
      required: true
      exports:
        - ca-nt/nt428_eligible_dependant_amount_line_16
        - ca-nt/nt428_eligible_dependant_amount_allowed
    """)


def line_16(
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
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nt/nt428_credits"]
    artifact = sheet.get(NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "17842.00"),
        ("5000", "12842.00"),
        ("17842", "0.00"),
        ("30000", "0.00"),
        ("-500", "17842.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_not_below_zero(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_16(take_home_service, dependant) == D(amount)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, None) is None


@pytest.mark.parametrize("partner", ["17000", "0", "-100"])
def test_line_16_beside_a_line_13_amount_is_refused(
    take_home_service: TakeHomeService, partner: str
) -> None:
    with pytest.raises(InputBelowBoundError, match="nt428_eligible_dependant_claim_allowed"):
        line_16(take_home_service, "17000", partner=partner)


def test_line_16_of_nothing_beside_a_line_13_amount_is_allowed(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, "17842", partner="17000") == D("0.00")


@pytest.mark.parametrize(("partner", "allowed"), [("17841.99", False), ("17842", True)])
def test_the_partner_base_is_where_line_13_stops_blocking_line_16(
    take_home_service: TakeHomeService, partner: str, allowed: bool
) -> None:
    if allowed:
        assert line_16(take_home_service, "10000", partner=partner) == D("7842.00")
    else:
        with pytest.raises(InputBelowBoundError):
            line_16(take_home_service, "10000", partner=partner)
