"""PE428 (2025) line 18, the amount for young children, and its lines 58229 and the printed $100,
from the real parts.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 18 and line 58230: Amount for young children
(complete the chart at the end of page 2) Line 58229: Number of months multiplied by $100 = ^". The
line is the total months of line 58229 (one `core/record_total` over the chart) times the printed
$100 (`core/credit_amount`), rounded half-up to the cent. With no child listed it is 0.00. Hand
figures: 17 months (6 and 11) is 1,700.00.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import compute, value

D = Decimal


@pytest.mark.parametrize(
    ("born", "months", "line_18"),
    [
        ((), "0", "0.00"),
        (((2025, 6, 15), (2025, 1, 31)), "17", "1700.00"),
    ],
)
def test_line_18_is_the_months_of_the_children_times_100(
    take_home_service: TakeHomeService, born: s.Born, months: str, line_18: str
) -> None:
    sheet = compute(s.service(take_home_service, s.LINE_58229), "20000", born=born)

    assert value(sheet, s.LINE_58229) == D(months)
    assert value(sheet, s.LINE_18) == D(line_18)


def test_the_part_is_one_multiply_step() -> None:
    assert s.part("pe428_line_18.yaml") == {
        "form": {"name": "ca-pe/pe428"},
        "capabilities": [
            {
                "name": "core/multiply",
                "title": "Amount for young children",
                "reference": "18",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {"multiplicand": s.LINE_58229, "multiplier": s.LINE_18_AMOUNT},
                "produces": {"output": s.LINE_18},
            }
        ],
    }


def test_the_printed_100_is_one_credit_amount_step() -> None:
    assert s.part("pe428_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each eligible month",
            "unit": "ca/cad",
            "params": {"amount": s.LINE_18_AMOUNT},
            "produces": {"output": s.LINE_18_AMOUNT},
        }
    ]


def test_the_part_is_one_record_total_of_the_months() -> None:
    assert s.part("pe428_line_18_months.yaml") == {
        "form": {"name": "ca-pe/pe428"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Total number of eligible months for all children",
                "reference": "58229",
                "unit": "core/months",
                "consumes": {"records": f"{s.CHART}.young_children_eligible_months"},
                "produces": {"output": s.LINE_58229},
            }
        ],
    }
