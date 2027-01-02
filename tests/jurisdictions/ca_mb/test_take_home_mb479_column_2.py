"""MB479 (2025) lines 1 to 5, column 2 "Your spouse or common-law partner", the parts' shape.

Form MB479 (CRA 5007-TC) prints a "Column 1 You" and a "Column 2 Your spouse or common-law partner"
box for lines 1 to 5. Column 2 is calculated from the partner answers, as BC479 column 2 is: the
partner's net income is Schedule 5's line 4, the UCCB and RDSP figures are Schedule 6's lines 9 and
11, each counted only when column 2 is completed. The values are pinned by
`test_take_home_mb479_column_2_values.py` and `end_to_end/test_return_manitoba_family_income.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb

PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
ROUNDING = {"rounding": "ca-mb/cent_rounding"}
COMPLETED = "ca-mb/mb479_column_2_completed_count"
NET_ENTERED = "ca-mb/mb479_spouse_net_income_entered_line_1"
NET = "ca-mb/mb479_spouse_net_income_line_1_column_2"
REPAYMENTS_ENTERED = "ca-mb/mb479_spouse_uccb_rdsp_repayments_entered"
REPAYMENTS = "ca-mb/mb479_spouse_uccb_rdsp_repayments_line_2_column_2"
BEFORE_BENEFITS = "ca-mb/mb479_spouse_income_with_repayments_line_3_column_2"
INCOME_ENTERED = "ca-mb/mb479_spouse_uccb_rdsp_income_entered"
INCOME = "ca-mb/mb479_spouse_uccb_rdsp_income_line_4_column_2"
LINE_5 = "ca-mb/mb479_family_income_column_2_line_5"


def _total(title: str, records: str, blank: str, output: str) -> dict[str, Any]:
    return {
        "name": "core/record_total",
        "title": title,
        "unit": "ca/cad",
        "consumes": {"records": records},
        "blank": {"records": {blank: "0"}},
        "produces": {"output": output},
    }


def _counted(title: str, reference: str, amount: str, output: str) -> dict[str, Any]:
    return {
        "name": "core/times_count",
        "title": title,
        "reference": reference,
        "unit": "ca/cad",
        "params": ROUNDING,
        "consumes": {"amount": amount, "count": COMPLETED},
        "produces": {"output": output},
    }


EXPECTED = {
    1: [
        _total(
            "Net income from line 23600 of the partner's return",
            "ca/schedule_5.spouse_net_income_line_4_if_spouse",
            "ca/spouse_net_income_line_4_if_spouse",
            NET_ENTERED,
        ),
        _counted(
            "Net income from line 23600 of the return, your spouse or common-law partner",
            "1 column 2",
            NET_ENTERED,
            NET,
        ),
    ],
    2: [
        _total(
            "Amount from lines 21300 and 23200 of the partner's return (UCCB and RDSP repayments)",
            "ca/schedule_6.cwb_spouse_uccb_and_rdsp_repayment_line_9",
            "ca/cwb_spouse_uccb_and_rdsp_repayment_line_9",
            REPAYMENTS_ENTERED,
        ),
        _counted(
            "Total of the universal child care benefit (UCCB) repayment (line 21300 of the return) "
            "and the registered disability savings plan (RDSP) income repayment (included on line "
            "23200 of the return), your spouse or common-law partner",
            "2 column 2",
            REPAYMENTS_ENTERED,
            REPAYMENTS,
        ),
    ],
    3: [
        {
            "name": "core/sum",
            "reference": "3 column 2",
            "unit": "ca/cad",
            "params": ROUNDING,
            "consumes": {"parts": [NET, REPAYMENTS]},
            "produces": {"output": BEFORE_BENEFITS},
        }
    ],
    4: [
        _total(
            "Amount from lines 11700 and 12500 of the partner's return (UCCB and RDSP income)",
            "ca/schedule_6.cwb_spouse_uccb_and_rdsp_income_line_11",
            "ca/cwb_spouse_uccb_and_rdsp_income_line_11",
            INCOME_ENTERED,
        ),
        _counted(
            "Total of the UCCB income (line 11700 of the return) and RDSP income (line 12500 of "
            "the return), your spouse or common-law partner",
            "4 column 2",
            INCOME_ENTERED,
            INCOME,
        ),
    ],
    5: [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "5 column 2",
            "unit": "ca/cad",
            "params": ROUNDING,
            "consumes": {"amount": BEFORE_BENEFITS, "less": INCOME},
            "produces": {"output": LINE_5},
        }
    ],
}


@pytest.mark.parametrize("line", EXPECTED)
def test_the_column_2_part_has_exactly_these_steps(line: int) -> None:
    part = yaml.safe_load((PARTS / f"mb479_line_{line}_column_2.yaml").read_text(encoding="utf-8"))

    assert part == {"form": {"name": "ca-mb/mb479"}, "capabilities": EXPECTED[line]}
