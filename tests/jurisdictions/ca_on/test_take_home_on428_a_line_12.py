"""ON428-A (2025) lines 10 to 12, real engine.

Form text (Schedule ON428-A, CRA 5006-A-25E): "Line 10: Amount from line 11700 of your return";
"Line 11: Amount of RDSP income included on line 12500 of your return"; "Line 12: Line 10 plus line
11". Lines 10 and 11 are record totals of the T1's exports and line 12 is their sum. A salary
alone has neither.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.jurisdictions.ca_on.end_to_end.test_on428_a import FORM, HEADER, PARTS
from tests.kinds import bundled_kinds

D = Decimal


def _lines(take_home_service: TakeHomeService, given: dict[str, str], *names: str) -> list[Decimal]:
    kinds = bundled_kinds()
    request = TaxCalculationRequest(
        JurisdictionCode("CA-ON"),
        2025,
        (
            Artifact(EMPLOYMENT_INCOME, D("30000")),
            *(
                Artifact(kinds.kind(name), kinds.kind(name).value_type(value))
                for name, value in given.items()
            ),
        ),
    )
    (sheet,) = take_home_service(HEADER, FORM, *PARTS).compute(request)["ca-on/on428_a"]
    return [sheet.get(kinds.kind(f"ca-on/{name}")).value for name in names]


def test_a_salary_alone_has_no_uccb_or_rdsp_income(take_home_service: TakeHomeService) -> None:
    assert _lines(take_home_service, {}, "lift_uccb_rdsp_income_line_12") == [D("0.00")]


def test_line_12_adds_lines_10_and_11(take_home_service: TakeHomeService) -> None:
    given = {"ca/uccb_income": "2000", "ca/rdsp_income": "3000"}

    assert _lines(
        take_home_service,
        given,
        "lift_uccb_income_line_10",
        "lift_rdsp_income_line_11",
        "lift_uccb_rdsp_income_line_12",
    ) == [D("2000"), D("3000"), D("5000.00")]
