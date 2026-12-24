"""NS428 (2025) line 58229, the total number of eligible months, from the real parts.

Form text (Form NS428, CRA 5003-C): chart "Total number of eligible months for all children =";
"Enter the total number of months on line 58229 of page 1."; "Line 18 and line 58230: Amount for
young children (complete the chart on the last page of this form) Line 58229: Number of months
multiplied by $100 =". One `core/record_total` over the months of each child's column times the
lower net income claim (`core/times_count`); with no child listed it is 0.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

D = Decimal


def test_the_part_is_the_months_total_times_the_lower_income_claim() -> None:
    assert s.part("ns428_line_18_months.yaml") == {
        "form": {"name": "ca-ns/ns428"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Months of all children before the lower net income rule",
                "unit": "core/months",
                "consumes": {"records": f"{s.CHART}.young_children_eligible_months"},
                "produces": {"output": "ca-ns/ns428_young_children_months_total"},
            },
            {
                "name": "core/times_count",
                "title": "Total number of eligible months for all children",
                "reference": "58229",
                "unit": "core/months",
                "params": {"rounding": "ca-ns/exact_rounding"},
                "consumes": {
                    "amount": "ca-ns/ns428_young_children_months_total",
                    "count": "ca-ns/ns428_young_children_lower_income_claim",
                },
                "produces": {"output": s.LINE_58229},
            },
        ],
    }


@pytest.mark.parametrize(
    ("born", "total"),
    [
        ((), "0"),
        (((2025, 3, 15),), "9"),
        (((2025, 6, 15), (2025, 1, 31)), "17"),  # 6 (July to December) and 11 (February on)
    ],
)
def test_line_58229_adds_the_months_of_the_children(
    tmp_path: Path, born: tuple[tuple[int, int, int], ...], total: str
) -> None:
    assert s.line(tmp_path, "20000", s.LINE_58229, born=born) == D(total)


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_58229)

    assert kind is ns_catalog.NS428_YOUNG_CHILDREN_MONTHS_LINE_58229
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
