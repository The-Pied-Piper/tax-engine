"""NU428 (2025) line 18, the amount for young children, from the real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 18 and line 58230: Amount for young children less
than 6 years of age (complete the chart on the last page) Line 63710: Number of children multiplied
by $1,200 ="; the line is the number of children of line 63710 times the printed $1,200, rounded
half-up to the cent through `ca-nu/cent_rounding`. With no child listed it is 0.00. Hand figures:
1 child 1,200.00, 3 children 3,600.00.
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
    ("born", "line_18"),
    [
        ((), "0.00"),
        # Counted: 2025-03-15, 2019-01-02 (5 on 1 January) and 2024-02-29; not 2019-01-01 (6).
        (((2025, 3, 15), (2019, 1, 2), (2019, 1, 1), (2024, 2, 29)), "3600.00"),
    ],
)
def test_line_18_is_the_number_of_children_who_count_times_1200(
    take_home_service: TakeHomeService,
    born: tuple[tuple[int, int, int], ...],
    line_18: str,
) -> None:
    service = take_home_service(
        HEADER, form(LINE_63710, LINE_18), *FEDERAL_PARTS, *DEPENDANT_PARTS, *CHART_PARTS
    )
    sheet = compute(service, "20000", born=born)

    assert value(sheet, LINE_18) == D(line_18)


def test_the_part_is_one_multiply_step() -> None:
    assert _part("nu428_credits_line_18.yaml") == {
        "form": {"name": "ca-nu/nu428_credits"},
        "capabilities": [
            {
                "name": "core/multiply",
                "title": "Amount for young children less than 6 years of age",
                "reference": "18",
                "unit": "ca/cad",
                "params": {"rounding": "ca-nu/cent_rounding"},
                "consumes": {"multiplicand": LINE_63710, "multiplier": PER_CHILD},
                "produces": {"output": LINE_18},
            }
        ],
    }
