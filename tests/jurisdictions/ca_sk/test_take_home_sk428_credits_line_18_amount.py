"""SK428 (2025) line 18, the printed $7,704 of the dependent children row.

Form text (Form SK428, CRA 5008-C): "multiplied by $7,704 =". `core/credit_amount` takes the printed
7,704 from the `ca-sk/dependent_children_amount_line_18` dataset; it is not a line of the form, so
it has no reference.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import tax_engine.jurisdictions.ca_sk.catalog as sk_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_sk import sk428_credits_support as s
from tests.jurisdictions.ca_sk.support import saskatchewan_kinds
from tests.kinds import non_negative

AMOUNT = "ca-sk/dependent_children_amount_line_18"


def test_line_18_amount_is_the_printed_figure(tmp_path: Path) -> None:
    sheet = s.sheet(tmp_path, "20000", ("sk428_credits_line_18_amount.yaml",), (AMOUNT,))

    assert s.value(sheet, AMOUNT) == Decimal("7704.00")


def test_the_part_is_one_credit_amount_step() -> None:
    assert s.part("sk428_credits_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": AMOUNT},
            "produces": {"output": AMOUNT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = saskatchewan_kinds().kind(AMOUNT)

    assert kind is sk_catalog.SK428_DEPENDENT_CHILDREN_AMOUNT_PER_CHILD_LINE_18
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
