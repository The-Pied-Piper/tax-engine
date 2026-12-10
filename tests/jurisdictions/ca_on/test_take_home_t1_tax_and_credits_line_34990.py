"""`t1_tax_and_credits_line_34990.yaml`: the steps the part declares."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "t1_tax_and_credits" / "t1_tax_and_credits_line_34990.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/t1_tax_and_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_9_allowable_donations.first_tier_donation_credit"},
            "produces": {"output": "ca/top_up_schedule_9_line_22"},
        },
        {
            "name": "core/sum",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "parts": ["ca/credit_amounts_at_credit_rate", "ca/top_up_schedule_9_line_22"]
            },
            "produces": {"output": "ca/top_up_credits_base"},
        },
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca/top_up_threshold"},
            "produces": {"output": "ca/top_up_threshold"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Credits over the top-up threshold",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"amount": "ca/top_up_credits_base", "less": "ca/top_up_threshold"},
            "produces": {"output": "ca/top_up_excess"},
        },
        {
            "name": "core/apply_rate",
            "title": "Top-up tax credit",
            "reference": "34990",
            "unit": "ca/cad",
            "params": {"rate": "ca/top_up_rate"},
            "consumes": {"base": "ca/top_up_excess"},
            "produces": {"output": "ca/top_up_tax_credit"},
        },
    ]
