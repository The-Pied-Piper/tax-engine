"""Schedule ON(S11) (2025) line 8, as the part file builds it.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Line 8: Line 6 minus line 7 ... =" (line 6 is
line 1 and line 7 is line 5, copies with no step).
The line's values are pinned by the composed run in `test_take_home_on_s11.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_on
from tax_engine.domain.kinds import AmountKind
from tests.kinds import bundled_kinds, non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_on.__file__).parent
    / "manifests"
    / "2025"
    / "on_s11_line_8.yaml"
)
KIND = "ca-on/on_s11_carry_forward_line_8"
STEPS: list[dict[str, Any]] = [
    {
        "name": "core/subtract",
        "reference": "8",
        "unit": "ca/cad",
        "params": {"rounding": "ca-on/cent_rounding"},
        "consumes": {
            "amount": "ca-on/on_s11_unused_amounts_line_1",
            "less": "ca-on/on_s11_amount_claimed_line_5",
        },
        "produces": {"output": "ca-on/on_s11_carry_forward_line_8"},
    }
]


def test_the_part_is_the_schedule_line_8_steps() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on_s11"}
    # The titles are wording; every other key is pinned.
    assert [
        {key: value for key, value in step.items() if key != "title"}
        for step in part["capabilities"]
    ] == STEPS


def test_the_line_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = bundled_kinds().kind(KIND)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
