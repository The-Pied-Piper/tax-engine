"""`schedule_9_allowable_donations_line_21.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_21.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/subtract",
            "reference": "G",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "amount": "ca/donations_over_first_tier",
                "less": "ca/high_income_donations",
            },
            "produces": {"output": "ca/regular_rate_donations"},
        },
        {
            "name": "core/apply_rate",
            "reference": "21",
            "unit": "ca/cad",
            "params": {"rate": "ca/donations_credit_rate_line_21"},
            "consumes": {"base": "ca/regular_rate_donations"},
            "produces": {"output": "ca/regular_rate_donation_credit"},
        },
    ]
