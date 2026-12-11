"""`schedule_5_line_30400_line_3.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_line_3.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "30400 line 3",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/eligible_dependant_basic_personal_amount_line_1"]},
            "produces": {"output": "ca/eligible_dependant_amount_line_3"},
        }
    ]
