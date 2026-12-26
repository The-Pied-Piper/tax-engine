"""PE428 (2025) line 77, the reduction for a spouse or common-law partner.

Form text (Form PE428, CRA 5002-C, 5002-c-25e.txt): "Line 77 and line 63390: Reduction for spouse or
common-law partner (if you had a spouse or common-law partner on December 31, 2025) Claim $350".
Line 77 is 350.00 with a partner on December 31 and 0.00 without (a blank answer is 0).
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
LINE = "ca-pe/pe428_reduction_for_spouse_or_common_law_partner_line_77"
CLAIM = "ca-pe/pe428_reduction_for_spouse_or_common_law_partner_claim"


@pytest.mark.parametrize(
    ("given", "amount"),
    [
        (PARTNER, "350.00"),
        ({**PARTNER, "ca/spouse_or_common_law_partner_on_december_31": "0"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_77(take_home_service: TakeHomeService, given: dict[str, str], amount: str) -> None:
    assert reduction_line(take_home_service, LINE, given) == D(amount)


def test_the_part_is_the_printed_claim_times_the_partner_answer() -> None:
    assert part_capabilities("pe428_line_77.yaml") == [
        {
            "name": "core/credit_amount",
            "title": "Reduction for spouse or common-law partner claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-pe/reduction_for_spouse_or_common_law_partner"},
            "produces": {"output": CLAIM},
        },
        {
            "name": "core/times_count",
            "title": "Reduction for spouse or common-law partner",
            "reference": "77",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {
                "amount": CLAIM,
                "count": "ca-pe/pe428_spouse_or_common_law_partner_on_december_31",
            },
            "blank": {"count": "0"},
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(LINE)

    assert kind is catalog.PE428_REDUCTION_FOR_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_77
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
