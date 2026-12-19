"""ON428-A (2025), the choice between Part A and Part B, real engine.

Form text (Schedule ON428-A, CRA 5006-A-25E): "If you were single at the end of the year, complete
Part A to calculate your credit. If you had a spouse or common-law partner at the end of the year,
complete Part B on the next page." The T1's checked partner answer chooses line 41 (with a
partner) or line 20 (without), for the credit and for the reduction (line 40 or line 19).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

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


@pytest.mark.parametrize(
    ("answer", "credit", "reduction"),
    [
        # Part A: line 20 is 875.00 and line 19 is 0.00 at a $30,000 salary.
        ("0", "875.00", "0.00"),
        # Part B with a partner of 40,000: line 41 is 638.25, line 40 is 236.75.
        ("1", "638.25", "236.75"),
    ],
)
def test_the_partner_answer_chooses_the_part_that_applies(
    take_home_service: TakeHomeService, answer: str, credit: str, reduction: str
) -> None:
    given = {
        "ca/spouse_or_common_law_partner_on_december_31": answer,
        "ca/spouse_net_income_line_4": "40000",
    }

    assert _lines(take_home_service, given, "lift_credit", "lift_credit_reduction") == [
        D(credit),
        D(reduction),
    ]
