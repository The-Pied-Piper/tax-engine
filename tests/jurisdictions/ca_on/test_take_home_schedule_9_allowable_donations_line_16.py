"""`schedule_9_allowable_donations_line_16.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_16.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "16",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "amount": "ca/donations_over_first_tier",
                "less": "ca/ecological_gifts_before_2016",
            },
            "blank": {"less": "0"},
            "produces": {"output": "ca/donations_over_first_tier_after_2016_gifts"},
        }
    ]
