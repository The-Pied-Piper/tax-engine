"""`schedule_5_line_30400_line_5.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_line_5.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/eligible_dependant_net_income_line_4"]},
            "blank": {"ca/eligible_dependant_net_income_line_4": "pass_on"},
            "produces": {"output": "ca/eligible_dependant_net_income_line_4_not_below_zero"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Amount for an eligible dependant",
            "reference": "30400 line 5",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "amount": "ca/eligible_dependant_amount_line_3",
                "less": "ca/eligible_dependant_net_income_line_4_not_below_zero",
            },
            "blank": {"less": "pass_on"},
            "produces": {"output": "ca/eligible_dependant_amount_line_30400"},
        },
        {
            "name": "core/sum",
            "title": "Amount for an eligible dependant",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/eligible_dependant_amount_line_30400"]},
            "blank": {"ca/eligible_dependant_amount_line_30400": "0"},
            "produces": {"output": "ca/eligible_dependant_amount_claimed"},
        },
    ]
