"""Schedule ON(S11) (2025) line 3, as the part file builds it.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Line 3: Enter the amount from line 31 of your
Form ON428."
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
    / "on_s11_line_3.yaml"
)
KIND = "ca-on/on_s11_credits_line_3"
STEPS: list[dict[str, Any]] = [
    {
        "name": "core/record_total",
        "reference": "3",
        "unit": "ca/cad",
        "consumes": {"records": "ca-on/on428.on428_credits_with_disability_line_31"},
        "produces": {"output": "ca-on/on_s11_credits_line_3"},
    }
]


def test_the_part_is_the_schedule_line_3_steps() -> None:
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
