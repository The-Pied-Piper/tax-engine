"""PE428 (2025) line 18, the amount for young children, from the real parts.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 18 and line 58230: Amount for young children
(complete the chart at the end of page 2) Line 58229: Number of months multiplied by $100 = ^". The
line is the total months of line 58229 times the printed $100, rounded half-up to the cent through
`ca-pe/cent_rounding`. With no child listed it is 0.00. Hand figures: 17 months is 1,700.00, 9
months 900.00.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.jurisdictions.ca_pe.catalog as pe_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal


@pytest.mark.parametrize(
    ("born", "line_18"),
    [
        ((), "0.00"),
        (((2025, 3, 15),), "900.00"),
        (((2025, 6, 15), (2025, 1, 31)), "1700.00"),
    ],
)
def test_line_18_is_the_months_times_100(
    take_home_service: TakeHomeService, born: s.Born, line_18: str
) -> None:
    assert s.line(take_home_service, "20000", s.LINE_18, born) == D(line_18)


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


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(s.LINE_18)

    assert kind is pe_catalog.PE428_YOUNG_CHILDREN_AMOUNT_LINE_18
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
