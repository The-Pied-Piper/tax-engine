"""`schedule_5_line_30400_line_1.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_line_1.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Basic personal amount from line 30000 of your return",
            "reference": "30400 line 1",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca/t1_personal_amounts_copied_by_provinces.basic_personal_amount"
            },
            "produces": {"output": "ca/eligible_dependant_basic_personal_amount_line_1"},
        }
    ]
