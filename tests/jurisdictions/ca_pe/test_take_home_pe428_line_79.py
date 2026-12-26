"""PE428 (2025) line 79, the reduction for an eligible dependant.

Form text (Form PE428, CRA 5002-C, 5002-c-25e.txt): "Line 79 and line 63410: Reduction for an
eligible dependant claimed on line 58160 Claim $350". The guide (5002-PC): "Claim $350 if you
claimed an amount for an eligible dependant on line 58160 of your Form PE428 and you did not
claim an amount on line 77."

Hand-computed: a dependant net income of 5,000 leaves line 16 at 8,687.00, so line 79 is 350.00;
13,687 or more leaves line 16 at 0.00, so line 79 is 0.00; no dependant net
income is no claim, 0.00. A partner beside a dependant claim is refused by Schedule 5 before line 79
is reached.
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


DEPENDANT = "ca/eligible_dependant_net_income_line_4"
LINE = "ca-pe/pe428_reduction_for_eligible_dependant_line_79"
BEFORE_CHECK = "ca-pe/pe428_reduction_for_eligible_dependant_before_check_line_79"
MOST = "ca-pe/pe428_reduction_for_eligible_dependant_most_line_79"
LINE_77 = "ca-pe/pe428_reduction_for_spouse_or_common_law_partner_line_77"


@pytest.mark.parametrize(
    ("given", "amount"),
    [
        ({DEPENDANT: "5000"}, "350.00"),
        ({DEPENDANT: "0"}, "350.00"),
        ({DEPENDANT: "13687"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_79(take_home_service: TakeHomeService, given: dict[str, str], amount: str) -> None:
    assert _line(take_home_service, LINE, given) == D(amount)


def test_the_part_is_two_untitled_helper_steps_and_the_titled_line() -> None:
    assert _capabilities("pe428_line_79.yaml") == [
        {
            "name": "core/amount_by_band",
            "title": "Reduction for an eligible dependant, before the line 77 check",
            "unit": "ca/cad",
            "params": {"table": "ca-pe/reduction_for_eligible_dependant_gate"},
            "consumes": {"base": "ca-pe/pe428_eligible_dependant_amount_line_16"},
            "blank": {"base": "0"},
            "produces": {"output": BEFORE_CHECK},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Most the reduction for an eligible dependant may be, less line 77",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": BEFORE_CHECK, "less": LINE_77},
            "produces": {"output": MOST},
        },
        {
            "name": "core/at_most",
            "title": "Reduction for an eligible dependant claimed on line 58160",
            "reference": "79",
            "unit": "ca/cad",
            "consumes": {"amount": BEFORE_CHECK, "bound": MOST},
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(LINE)

    assert kind is catalog.PE428_REDUCTION_FOR_ELIGIBLE_DEPENDANT_LINE_79
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
