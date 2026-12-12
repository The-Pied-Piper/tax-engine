"""NS428 (2025) line 18, the printed $100 of the amount for young children, as the Nova Scotia
take-home manifest wires it.

Form text (Form NS428, CRA 5003-C): "Line 58229: Number of months multiplied by $100 =".
`core/credit_amount` takes the printed 100 from the `ca-ns/young_children_amount_per_month_line_18`
dataset; it is not a line of the form, so it has no reference.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative


def test_the_amount_is_the_printed_figure(tmp_path: Path) -> None:
    assert s.line(tmp_path, "20000", s.LINE_18_AMOUNT) == Decimal("100.00")


def test_the_part_is_one_credit_amount_step() -> None:
    assert s.part("ns428_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each eligible month",
            "unit": "ca/cad",
            "params": {"amount": s.LINE_18_AMOUNT},
            "produces": {"output": s.LINE_18_AMOUNT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_18_AMOUNT)

    assert kind is ns_catalog.NS428_YOUNG_CHILDREN_AMOUNT_PER_MONTH_LINE_18
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
