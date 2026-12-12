"""PE428 (2025) line 18, the printed $100 of the amount for young children, as the Prince Edward
Island take-home manifest wires it.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 58229: Number of months multiplied by $100 = ^".
`core/credit_amount` takes the printed 100 from the `ca-pe/young_children_amount_per_month_line_18`
dataset; it is not a line of the form, so it has no reference.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.jurisdictions.ca_pe.catalog as pe_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_pe import pe428_young_children_support as s
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative


def test_the_amount_is_the_printed_figure(take_home_service: TakeHomeService) -> None:
    assert s.line(take_home_service, "20000", s.LINE_18_AMOUNT) == Decimal("100.00")


def test_the_part_is_one_credit_amount_step() -> None:
    assert s.part("pe428_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each eligible month",
            "unit": "ca/cad",
            "params": {"amount": s.LINE_18_AMOUNT},
            "produces": {"output": s.LINE_18_AMOUNT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(s.LINE_18_AMOUNT)

    assert kind is pe_catalog.PE428_YOUNG_CHILDREN_AMOUNT_PER_MONTH_LINE_18
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
