"""`schedule_5_line_5.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_5.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/spouse_net_income_line_4_if_spouse"]},
            "blank": {"ca/spouse_net_income_line_4_if_spouse": "pass_on"},
            "produces": {"output": "ca/spouse_net_income_line_4_if_spouse_not_below_zero"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Spouse or common-law partner amount",
            "reference": "5",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "amount": "ca/spouse_amount_line_3",
                "less": "ca/spouse_net_income_line_4_if_spouse_not_below_zero",
            },
            "blank": {"less": "pass_on"},
            "produces": {"output": "ca/spouse_amount_line_30300"},
        },
        {
            "name": "core/sum",
            "title": "Spouse or common-law partner amount",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/spouse_amount_line_30300"]},
            "blank": {"ca/spouse_amount_line_30300": "0"},
            "produces": {"output": "ca/spouse_amount_claimed"},
        },
    ]
