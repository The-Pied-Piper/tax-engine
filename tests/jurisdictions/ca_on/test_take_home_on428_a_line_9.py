"""ON428-A (2025) lines 7 to 9, real engine.

Form text (Schedule ON428-A, CRA 5006-A-25E): "Line 7: Amount from line 21300 of your return";
"Line 8: Amount of registered disability savings plan (RDSP) income repayment included on line
23200 of your return"; "Line 9: Add lines 6 to 8.". Lines 7 and 8 are record totals of the T1's
exports and line 9 is their sum with line 6, in line order. A salary alone has neither repayment.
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


def test_a_salary_alone_has_no_repayments(take_home_service: TakeHomeService) -> None:
    assert _lines(
        take_home_service, {}, "lift_uccb_repayment_line_7", "lift_rdsp_repayment_line_8"
    ) == [D("0"), D("0")]


def test_line_9_adds_lines_6_to_8(take_home_service: TakeHomeService) -> None:
    # Net income 29,735.00 less the 1,000 and 500 repayments (line 6 is 28,235.00); line 9 adds
    # them back.
    given = {"ca/uccb_repayment": "1000", "ca/rdsp_income_repayment": "500"}

    assert _lines(
        take_home_service,
        given,
        "lift_net_income",
        "lift_uccb_repayment_line_7",
        "lift_rdsp_repayment_line_8",
        "lift_income_and_repayments_line_9",
    ) == [D("28235.00"), D("1000"), D("500"), D("29735.00")]
