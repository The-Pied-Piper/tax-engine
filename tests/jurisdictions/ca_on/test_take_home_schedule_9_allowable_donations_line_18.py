"""`schedule_9_allowable_donations_line_18.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_18.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "reference": "18",
            "unit": "ca/cad",
            "params": {"amount": "ca/donation_high_income_threshold"},
            "produces": {"output": "ca/donation_high_income_threshold"},
        }
    ]
