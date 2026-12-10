"""`schedule_9_allowable_donations_line_15_inputs.yaml`: the input the part declares."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS
    / "schedule_9_allowable_donations"
    / "schedule_9_allowable_donations_line_15_inputs.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["inputs"] == [
        {
            "name": "ca/ecological_gifts_before_2016",
            "title": "Ecological gifts made after February 10, 2014, and before 2016",
            "reference": "15",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "basis": (
                "Line 15 and line 34210: Total ecological gifts made after February 10, 2014, "
                "and before 2016 included in the amount on line 11"
            ),
        }
    ]
