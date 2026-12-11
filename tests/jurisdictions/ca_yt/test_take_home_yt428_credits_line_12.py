"""YT428 (2025) line 12, the amount for an eligible dependant.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 12 and line 58160: Amount for an eligible
dependant (amount from line 30400 of your return)". A copy of the amount Schedule 5 allows on line
30400 of the return; the form prints no maximum. A request that gives no dependant net income
claims nothing, so the line is 0.00.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_yt.catalog import YT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_12
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, FORM_NAME, HEADER, form

D = Decimal
IDENTIFIER = "ca-yt/yt428_eligible_dependant_amount_line_12"
PARTS = (*FEDERAL_PARTS, "yt428_credits_line_12.yaml")


def line_12(take_home_service: TakeHomeService, dependant: str | None) -> Decimal:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-YT"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM_NAME]
    artifact = sheet.get(YT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_12)
    return artifact.value


@pytest.mark.parametrize(
    ("dependant", "expected"),
    [("0", "16129.00"), ("10000.50", "6128.50"), ("16129", "0.00"), ("20000", "0.00")],
)
def test_line_12_is_the_amount_schedule_5_allows_on_line_30400(
    take_home_service: TakeHomeService, dependant: str, expected: str
) -> None:
    assert line_12(take_home_service, dependant) == D(expected)


def test_line_12_is_zero_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_12(take_home_service, None) == D("0.00")
