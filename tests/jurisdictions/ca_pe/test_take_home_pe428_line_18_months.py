"""PE428 (2025) line 58229, the total number of eligible months, from the real parts.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 58229: Number of months multiplied by $100 = ^".
One `core/record_total` over the chart times the lower net income claim; with no child listed it
is 0. Hand figure: 6 and 11 months is 17.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import compute, value

D = Decimal


@pytest.mark.parametrize(
    ("born", "months"),
    [
        ((), "0"),
        (((2025, 6, 15), (2025, 1, 31)), "17"),
    ],
)
def test_line_58229_adds_the_months_of_the_children(
    take_home_service: TakeHomeService, born: s.Born, months: str
) -> None:
    sheet = compute(s.service(take_home_service, s.LINE_58229), "20000", born=born)

    assert value(sheet, s.LINE_58229) == D(months)


def test_the_part_is_the_months_total_times_the_lower_income_claim() -> None:
    assert s.part("pe428_line_18_months.yaml") == {
        "form": {"name": "ca-pe/pe428"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Months of all children before the lower net income rule",
                "unit": "core/months",
                "consumes": {"records": f"{s.CHART}.young_children_eligible_months"},
                "produces": {"output": "ca-pe/pe428_young_children_months_total"},
            },
            {
                "name": "core/times_count",
                "title": "Total number of eligible months for all children",
                "reference": "58229",
                "unit": "core/months",
                "params": {"rounding": "ca-pe/exact_rounding"},
                "consumes": {
                    "amount": "ca-pe/pe428_young_children_months_total",
                    "count": "ca-pe/pe428_young_children_lower_income_claim",
                },
                "produces": {"output": s.LINE_58229},
            },
        ],
    }
