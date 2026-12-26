"""PE428 (2025) line 77, the reduction for a spouse or common-law partner.

Form text (Form PE428, CRA 5002-C, 5002-c-25e.txt): "Line 77 and line 63390: Reduction for spouse or
common-law partner (if you had a spouse or common-law partner on December 31, 2025) Claim $350".
Line 77 is 350.00 with a partner on December 31 and 0.00 without (a blank answer is 0).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe import catalog
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import CHAIN_81, HEADER, compute, form, value
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
PARTNER = {
    "ca/spouse_or_common_law_partner_on_december_31": "1",
    "ca/spouse_net_income_line_4": "0",
}


EXPORTS = (
    "ca-pe/pe428_tax_line_67",
    "ca-pe/pe428_net_income_line_68",
    "ca-pe/pe428_uccb_repayment_line_69",
    "ca-pe/pe428_family_income_line_70",
    "ca-pe/pe428_uccb_income_line_71",
    "ca-pe/pe428_adjusted_family_income_line_72",
    "ca-pe/pe428_adjusted_family_income_line_73",
    "ca-pe/low_income_reduction_basic",
    "ca-pe/pe428_low_income_reductions_total_line_81",
)


def _line(take_home_service: TakeHomeService, identifier: str, given: dict[str, str]) -> Decimal:
    service = take_home_service(HEADER, form(*EXPORTS, identifier), *CHAIN_81)
    return value(compute(service, "70000", given), identifier)


def _capabilities(part: str) -> list[dict[str, Any]]:
    capabilities = yaml.safe_load((PE_PARTS / part).read_text(encoding="utf-8"))["capabilities"]
    assert isinstance(capabilities, list)
    return capabilities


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
    assert _line(take_home_service, LINE, given) == D(amount)


def test_the_part_is_the_printed_claim_times_the_partner_answer() -> None:
    assert _capabilities("pe428_line_77.yaml") == [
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
