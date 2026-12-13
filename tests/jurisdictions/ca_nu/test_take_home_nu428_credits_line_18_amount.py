"""NU428 (2025) line 18, the printed $1,200 of the amount for young children, from the real part.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 63710: Number of children multiplied by $1,200 =".
`core/credit_amount` takes the printed 1,200; it is not a line of the form, so it has no reference.
"""

from __future__ import annotations

import yaml

from tests.jurisdictions.ca_nu.conftest import NUNAVUT_PARTS

PER_CHILD = "ca-nu/young_children_amount_per_child_line_18"


def _part(name: str) -> dict[str, object]:
    part = yaml.safe_load((NUNAVUT_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_printed_1200_is_one_credit_amount_step() -> None:
    assert _part("nu428_credits_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each child",
            "unit": "ca/cad",
            "params": {"amount": PER_CHILD},
            "produces": {"output": PER_CHILD},
        }
    ]
