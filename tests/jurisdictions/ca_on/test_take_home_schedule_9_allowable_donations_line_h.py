"""`schedule_9_allowable_donations_line_h.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS / "schedule_9_allowable_donations" / "schedule_9_allowable_donations_line_h.yaml"
)


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_9_allowable_donations"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "reference": "H",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_9.donations_and_gifts_line_13"},
            "produces": {"output": "ca/donations_first_tier"},
        }
    ]
