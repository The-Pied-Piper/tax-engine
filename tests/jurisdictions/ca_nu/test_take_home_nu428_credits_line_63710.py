"""NU428 (2025) line 63710, the number of children, from the real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 63710: Number of children multiplied by
$1,200 ="; one `core/record_total` over the children counted in the chart (less than 6 years of age
at any time in 2025) times the lower net income claim. With no child listed it is 0.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tests.jurisdictions.ca_nu.conftest import NUNAVUT_PARTS, TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    DEPENDANT_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)

D = Decimal
LINE_18 = "ca-nu/nu428_young_children_amount_line_18"
LINE_63710 = "ca-nu/nu428_young_children_number_line_63710"
PER_CHILD = "ca-nu/young_children_amount_per_child_line_18"


def _part(name: str) -> dict[str, object]:
    part = yaml.safe_load((NUNAVUT_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


@pytest.mark.parametrize(
    ("born", "count"),
    [
        ((), "0"),
        # Counted: 2025-03-15, 2019-01-02 (5 on 1 January) and 2024-02-29; not 2019-01-01 (6).
        (((2025, 3, 15), (2019, 1, 2), (2019, 1, 1), (2024, 2, 29)), "3"),
    ],
)
def test_line_63710_counts_the_children_under_6(
    take_home_service: TakeHomeService,
    born: tuple[tuple[int, int, int], ...],
    count: str,
) -> None:
    service = take_home_service(
        HEADER, form(LINE_63710, LINE_18), *FEDERAL_PARTS, *DEPENDANT_PARTS, *CHART_PARTS
    )
    sheet = compute(service, "20000", born=born)

    assert value(sheet, LINE_63710) == D(count)


def test_the_part_is_the_counts_total_times_the_lower_income_claim() -> None:
    assert _part("nu428_credits_line_63710.yaml") == {
        "form": {"name": "ca-nu/nu428_credits"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Children before the lower net income rule",
                "consumes": {"records": "ca-nu/young_children_chart.young_child_counted"},
                "produces": {"output": "ca-nu/nu428_young_children_number_total"},
            },
            {
                "name": "core/times_count",
                "title": "Number of children",
                "reference": "63710",
                "params": {"rounding": "ca-nu/exact_rounding"},
                "consumes": {
                    "amount": "ca-nu/nu428_young_children_number_total",
                    "count": "ca-nu/nu428_young_children_lower_income_claim",
                },
                "produces": {"output": LINE_63710},
            },
        ],
    }
