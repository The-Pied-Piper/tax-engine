"""The step list of each Schedule MB(S2) part and of MB428 line 40: which capability each line is,
what it reads and what it produces (the values are in `end_to_end/test_mb428_s2.py`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb

PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
S2 = {"name": "ca-mb/mb428_s2"}

# Part file, form, then each step as (capability, reference, output).
STEPS = {
    "mb428_s2_line_1.yaml": (
        S2,
        [
            ("core/first_record_count", None, "ca-mb/mb428_s2_partner_age_65_or_older"),
            ("core/times_count", "1", "ca-mb/mb428_s2_age_amount_line_1"),
        ],
    ),
    "mb428_s2_line_2.yaml": (
        S2,
        [
            ("core/credit_amount", None, "ca-mb/mb428_s2_pension_income_amount_maximum_line_2"),
            ("core/at_most", "2", "ca-mb/mb428_s2_pension_income_amount_checked_line_2"),
        ],
    ),
    "mb428_s2_line_5.yaml": (
        S2,
        [
            ("core/sum", "5", "ca-mb/mb428_s2_transferable_amounts_line_5"),
            (
                "ca-mb/amount_needing_a_figure",
                None,
                "ca-mb/mb428_s2_transferable_amounts_checked_line_5",
            ),
        ],
    ),
    "mb428_s2_line_6.yaml": (
        S2,
        [("ca/amount_or_divided_by_rate", "6", "ca-mb/mb428_s2_spouse_income_line_6")],
    ),
    "mb428_s2_line_10.yaml": (
        S2,
        [
            ("ca-mb/figure_needed_for_amount", None, "ca-mb/mb428_s2_line_7_checked"),
            ("ca-mb/figure_needed_for_amount", None, "ca-mb/mb428_s2_line_8_checked"),
            ("ca-mb/figure_needed_for_amount", None, "ca-mb/mb428_s2_line_9_checked"),
            ("core/sum", "10", "ca-mb/mb428_s2_deductions_line_10"),
        ],
    ),
    "mb428_s2_line_11.yaml": (
        S2,
        [("core/subtract_not_below_zero", "11", "ca-mb/mb428_s2_adjusted_income_line_11")],
    ),
    "mb428_s2_line_12.yaml": (
        S2,
        [("core/subtract_not_below_zero", "12", "ca-mb/mb428_s2_amounts_transferred_line_12")],
    ),
    "mb428_credits_line_40.yaml": (
        {"name": "ca-mb/mb428_credits"},
        [("core/record_total", "40", "ca-mb/mb428_amounts_transferred_from_spouse_line_40")],
    ),
}


@pytest.mark.parametrize("part", STEPS)
def test_each_part_is_its_form_and_its_steps_in_line_order(part: str) -> None:
    form, steps = STEPS[part]
    loaded: dict[str, Any] = yaml.safe_load((PARTS / part).read_text(encoding="utf-8"))

    assert loaded["form"] == form
    assert [
        (s["name"], s.get("reference"), s["produces"]["output"]) for s in loaded["capabilities"]
    ] == steps


def test_line_40_reads_the_schedule_export_and_the_schedule_exports_line_12() -> None:
    line_40 = yaml.safe_load((PARTS / "mb428_credits_line_40.yaml").read_text(encoding="utf-8"))
    form = yaml.safe_load((PARTS / "mb428_s2.yaml").read_text(encoding="utf-8"))

    (step,) = line_40["capabilities"]
    assert step["consumes"] == {"records": "ca-mb/mb428_s2.mb428_s2_amounts_transferred_line_12"}
    assert form["form"]["exports"] == ["ca-mb/mb428_s2_amounts_transferred_line_12"]
    assert form["form"]["required"] is True
