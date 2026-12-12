"""NS428 (2025) line 75, the printed $165 of the dependent children row, as the Nova Scotia
take-home manifest wires it.

Form text (Form NS428, CRA 5003-C): "multiplied by $165 =". `core/credit_amount` takes the printed
165 from the `ca-ns/dependent_children_amount_line_75` dataset; it is not a line of the form, so it
has no reference.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative


def test_line_75_amount_is_the_printed_figure(tmp_path: Path) -> None:
    assert s.line(tmp_path, "20000", s.LINE_75_AMOUNT) == Decimal("165.00")


def test_the_part_is_one_credit_amount_step() -> None:
    assert s.part("ns428_line_75_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": s.LINE_75_AMOUNT},
            "produces": {"output": s.LINE_75_AMOUNT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_75_AMOUNT)

    assert kind is ns_catalog.NS428_DEPENDENT_CHILDREN_AMOUNT_LINE_75
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
