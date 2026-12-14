"""Schedule ON(S11) (2025) line 2, as the part file builds it.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Enter the amount from line 26000 of your
return on line 2 if it is $52,886 or less. If it is more than $52,886, enter the result of the
following calculation: Amount from line 8 of your Form ON428 divided by 5.05% ="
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
    / "on_s11_line_2.yaml"
)
KIND = "ca-on/on_s11_income_base_line_2"
STEPS: list[dict[str, Any]] = [
    {
        "name": "core/record_total",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_deductions_from_net_income.taxable_income"},
        "produces": {"output": "ca-on/on_s11_taxable_income"},
    },
    {
        "name": "core/record_total",
        "unit": "ca/cad",
        "consumes": {"records": "ca-on/on428.on428_tax_on_taxable_income_line_8"},
        "produces": {"output": "ca-on/on_s11_ontario_tax_on_taxable_income"},
    },
    {
        "name": "ca/amount_or_divided_by_rate",
        "reference": "2",
        "unit": "ca/cad",
        "params": {"limit": "ca-on/unused_tuition_income_limit"},
        "consumes": {
            "amount": "ca-on/on_s11_taxable_income",
            "dividend": "ca-on/on_s11_ontario_tax_on_taxable_income",
        },
        "produces": {"output": "ca-on/on_s11_income_base_line_2"},
    },
]


def test_the_part_is_the_schedule_line_2_steps() -> None:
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
