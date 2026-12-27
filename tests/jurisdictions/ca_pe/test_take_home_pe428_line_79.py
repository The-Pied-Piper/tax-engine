"""PE428 (2025) line 79, the reduction for an eligible dependant.

Form text (Form PE428, CRA 5002-C, 5002-c-25e.txt): "Line 79 and line 63410: Reduction for an
eligible dependant claimed on line 58160 Claim $350". The guide (5002-PC): "Claim $350 if you
claimed an amount for an eligible dependant on line 58160 of your Form PE428 and you did not
claim an amount on line 77."

Hand-computed: a dependant net income of 5,000 leaves line 16 at 8,687.00, so line 79 is 350.00;
13,687 or more leaves line 16 at 0.00, so line 79 is 0.00; no dependant net income is no claim,
0.00. A partner on December 31 claims line 77, so line 79 is 0.00 whatever the dependant claim, even
with a high partner income (Schedule 5 refuses the dependant claim beside a partner the filer lived
with, supported or was supported by, so this case is a partner the filer did not).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe import catalog
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.reductions_support import PARTNER, part_capabilities, reduction_line
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
LINE = "ca-pe/pe428_reduction_for_eligible_dependant_line_79"
COUNT = "ca-pe/pe428_reduction_for_eligible_dependant_claimed"
CLAIM = "ca-pe/pe428_reduction_for_eligible_dependant_claim"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
HIGH_INCOME_PARTNER = {
    **PARTNER,
    "ca/spouse_net_income_line_4": "50000",
    "ca/partner_lived_with_supported_or_supported_by": "0",
}


@pytest.mark.parametrize(
    ("given", "amount"),
    [
        ({DEPENDANT: "5000"}, "350.00"),
        ({DEPENDANT: "0"}, "350.00"),
        ({DEPENDANT: "-100"}, "350.00"),
        ({DEPENDANT: "13687"}, "0.00"),
        ({}, "0.00"),
        ({**HIGH_INCOME_PARTNER, DEPENDANT: "5000"}, "0.00"),
    ],
)
def test_line_79(take_home_service: TakeHomeService, given: dict[str, str], amount: str) -> None:
    assert reduction_line(take_home_service, LINE, given) == D(amount)


def test_the_part_is_the_claim_conditions_the_printed_claim_and_their_product() -> None:
    assert part_capabilities("pe428_line_79.yaml") == [
        {
            "name": "ca/count_by_conditions",
            "title": "Amount claimed for an eligible dependant and none claimed on line 77",
            "params": {"conditions": "ca-pe/reduction_for_eligible_dependant_claim_conditions"},
            "consumes": {
                "counts": ["ca-pe/pe428_spouse_or_common_law_partner_on_december_31"],
                "amounts": ["ca-pe/pe428_eligible_dependant_amount_line_16"],
            },
            "blank": {"counts": "0", "amounts": "0"},
            "produces": {"output": COUNT},
        },
        {
            "name": "core/credit_amount",
            "title": "Reduction for an eligible dependant claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-pe/reduction_for_eligible_dependant"},
            "produces": {"output": CLAIM},
        },
        {
            "name": "core/times_count",
            "title": "Reduction for an eligible dependant claimed on line 58160",
            "reference": "79",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": CLAIM, "count": COUNT},
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(LINE)

    assert kind is catalog.PE428_REDUCTION_FOR_ELIGIBLE_DEPENDANT_LINE_79
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
