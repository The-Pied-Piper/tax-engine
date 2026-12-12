"""`schedule_5_line_30400_line_4_inputs.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_line_4_inputs.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["inputs"] == [
        {
            "name": "ca/eligible_dependant_net_income_line_4",
            "title": "Dependant's net income from line 23600 of their return",
            "reference": "30400 line 4",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": "Line 4 and line 51106: Dependant's net income from line 23600 of their "
            "return",
        }
    ]
