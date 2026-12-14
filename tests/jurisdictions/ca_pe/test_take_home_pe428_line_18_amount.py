"""PE428 (2025) line 18, the printed $100 of the amount for young children, from the real part.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 58229: Number of months multiplied by $100 = ^".
`core/credit_amount` takes the printed 100; it is not a line of the form, so it has no reference.
"""

from __future__ import annotations

from tests.jurisdictions.ca_pe import pe428_young_children_support as s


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
