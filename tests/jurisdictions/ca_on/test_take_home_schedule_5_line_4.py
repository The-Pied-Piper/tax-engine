"""`schedule_5_line_4.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_4.yaml"


def test_the_part_declares_the_spouse_answer_and_the_gated_line_4() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Had a spouse or common-law partner",
            "consumes": {
                "records": (
                    "ca/t1_lines_copied_by_provinces."
                    "spouse_or_common_law_partner_on_december_31_checked"
                )
            },
            "produces": {"output": "ca/schedule_5_spouse_or_common_law_partner"},
        },
        {
            "name": "core/amount_if_count",
            "title": (
                "Your spouse's or common-law partner's net income from line 23600 of their return"
            ),
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca/spouse_net_income_line_4",
                "count": "ca/schedule_5_spouse_or_common_law_partner",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca/spouse_net_income_line_4_if_spouse"},
        },
    ]
