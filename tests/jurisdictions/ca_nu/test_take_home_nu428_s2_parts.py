"""The step list of each Schedule NU(S2) part, its inputs and its form declaration: each step by
capability, reference and what it consumes and produces (the values are in
`end_to_end/test_nu428_s2.py`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu

PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nu/nu428_s2"}
P = "ca-nu/nu428_s2_"

# Part file -> steps in line order as (capability, reference, produced kind).
STEPS: dict[str, list[tuple[str, str | None, str]]] = {
    "nu428_s2_line_2.yaml": [
        ("core/first_record_count", None, P + "partner_age_65_or_older"),
        ("core/times_count", "2", P + "age_amount_line_2"),
    ],
    "nu428_s2_line_3.yaml": [
        ("core/credit_amount", None, P + "pension_income_amount_maximum_line_3"),
        ("core/at_most", "3", P + "pension_income_amount_line_3"),
    ],
    "nu428_s2_line_6.yaml": [
        ("core/sum", "6", P + "transferable_amounts_line_6"),
        ("ca/amount_needing_a_figure", None, P + "transferable_amounts_checked_line_6"),
    ],
    "nu428_s2_line_7.yaml": [
        ("ca/amount_or_divided_by_rate", "7", P + "spouse_income_line_7"),
    ],
    "nu428_s2_line_11.yaml": [
        ("ca/figure_needed_for_amount", None, P + "line_8_checked"),
        ("ca/figure_needed_for_amount", None, P + "line_9_checked"),
        ("ca/figure_needed_for_amount", None, P + "line_10_checked"),
        ("core/sum", "11", P + "deductions_line_11"),
    ],
    "nu428_s2_line_12.yaml": [
        ("core/subtract_not_below_zero", "12", P + "adjusted_income_line_12"),
    ],
    "nu428_s2_line_13.yaml": [
        ("core/subtract_not_below_zero", None, P + "unused_amounts"),
        ("core/first_record_count", None, P + "not_separated_90_days"),
        ("core/times_count", "13", P + "amounts_transferred_line_13"),
    ],
}
INPUTS = [
    "young_children_amount_line_1",
    "age_amount_line_2_input",
    "pension_income_amount_line_3_input",
    "disability_amount_line_4",
    "tuition_amount_line_5",
    "spouse_taxable_income_line_7_input",
    "spouse_tax_line_7_input",
    "line_8_input",
    "line_9_input",
    "line_10_input",
]


def _load(name: str) -> dict[str, Any]:
    loaded = yaml.safe_load((PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


@pytest.mark.parametrize("name", list(STEPS))
def test_each_part_is_its_form_and_its_steps_in_line_order(name: str) -> None:
    part = _load(name)

    assert part["form"] == FORM
    assert [
        (step["name"], step.get("reference"), step["produces"]["output"])
        for step in part["capabilities"]
    ] == STEPS[name]


def test_the_inputs_are_the_partners_figures_whole_cents_and_blank_where_the_form_needs_them() -> (
    None
):
    part = _load("nu428_s2_inputs.yaml")
    blank = {"spouse_taxable_income_line_7_input", "spouse_tax_line_7_input"} | {
        f"line_{n}_input" for n in (8, 9, 10)
    }

    assert part["form"] == FORM
    assert [i["name"] for i in part["inputs"]] == [P + name for name in INPUTS]
    assert all(i["whole_cents"] is True and i["required"] is False for i in part["inputs"])
    assert {i["name"].removeprefix(P) for i in part["inputs"] if i["default"] is None} == blank


def test_the_schedule_is_required_and_exports_line_13() -> None:
    form = _load("nu428_s2.yaml")["form"]

    assert form["name"] == "ca-nu/nu428_s2"
    assert form["required"] is True
    assert form["exports"] == [P + "amounts_transferred_line_13"]
