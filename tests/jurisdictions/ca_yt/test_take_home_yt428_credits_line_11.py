"""YT428 (2025) line 11, the spouse or common-law partner amount.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 11 and line 58120: Spouse or common-law partner
amount (amount from line 30300 of your return)". A copy of Schedule 5 line 5, the amount entered on
line 30300 of the return; the form prints no maximum. A request that gives no partner net income
claims nothing, so the line is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_yt.catalog import YT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_11
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, FORM_NAME, HEADER, form

D = Decimal
IDENTIFIER = "ca-yt/yt428_spouse_or_common_law_partner_amount_line_11"
PARTS = (*FEDERAL_PARTS, "yt428_credits_line_11.yaml")


def line_11(take_home_service: TakeHomeService, partner: str | None) -> Decimal:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-YT"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM_NAME]
    artifact = sheet.get(YT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_11)
    return artifact.value


@pytest.mark.parametrize(
    ("partner", "expected"),
    [("0", "16129.00"), ("10000.50", "6128.50"), ("16129", "0.00"), ("20000", "0.00")],
)
def test_line_11_is_the_amount_schedule_5_enters_on_line_30300(
    take_home_service: TakeHomeService, partner: str, expected: str
) -> None:
    assert line_11(take_home_service, partner) == D(expected)


def test_line_11_is_zero_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_11(take_home_service, None) == D("0.00")
