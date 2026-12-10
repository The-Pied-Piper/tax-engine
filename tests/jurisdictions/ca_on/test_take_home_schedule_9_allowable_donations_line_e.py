"""`schedule_9_allowable_donations_line_e.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_e.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "reference": "E",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_9.donations_and_gifts_line_14"},
            "produces": {"output": "ca/donations_over_first_tier"},
        }
    ]
