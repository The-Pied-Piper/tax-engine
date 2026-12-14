"""Schedule ON(S11) (2025) line 5, as the part file builds it.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Line 5: Enter whichever is less: amount from
line 1 or line 4. Enter this amount on line 58560 of your Form ON428."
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
    / "on_s11_line_5.yaml"
)
KIND = "ca-on/on_s11_amount_claimed_line_5"
STEPS: list[dict[str, Any]] = [
    {
        "name": "core/lesser_of",
        "reference": "5",
        "unit": "ca/cad",
        "consumes": {
            "amounts": [
                "ca-on/on_s11_unused_amounts_line_1",
                "ca-on/on_s11_income_base_less_credits_line_4",
            ]
        },
        "produces": {"output": "ca-on/on_s11_amount_claimed_line_5"},
    }
]


def test_the_part_is_the_schedule_line_5_steps() -> None:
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
