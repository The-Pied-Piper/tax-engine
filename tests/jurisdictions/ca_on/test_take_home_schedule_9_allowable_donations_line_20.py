"""`schedule_9_allowable_donations_line_20.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_20.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/lesser_of",
            "reference": "F",
            "unit": "ca/cad",
            "consumes": {
                "amounts": [
                    "ca/donations_over_first_tier_after_2016_gifts",
                    "ca/taxable_income_over_donation_threshold",
                ]
            },
            "produces": {"output": "ca/high_income_donations"},
        },
        {
            "name": "core/apply_rate",
            "reference": "20",
            "unit": "ca/cad",
            "params": {"rate": "ca/donations_credit_rate_line_20"},
            "consumes": {"base": "ca/high_income_donations"},
            "produces": {"output": "ca/high_income_donation_credit"},
        },
    ]
