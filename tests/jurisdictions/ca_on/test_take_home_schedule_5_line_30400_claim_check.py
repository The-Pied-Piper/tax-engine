"""`schedule_5_line_30400_claim_check.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_claim_check.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["capabilities"] == [
        {
            "name": "ca/yes_or_no_count",
            "title": "Living with, supporting, or being supported by your spouse or common-law "
            "partner",
            "consumes": {"count": "ca/partner_lived_with_supported_or_supported_by"},
            "blank": {"count": "1"},
            "produces": {"output": "ca/partner_lived_with_supported_or_supported_by_checked"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 30400 may be claimed beside line 30300",
            "params": {"conditions": "ca/schedule_5_line_30400_conditions"},
            "consumes": {
                "counts": [
                    "ca/schedule_5_spouse_or_common_law_partner",
                    "ca/partner_lived_with_supported_or_supported_by_checked",
                ],
                "amounts": ["ca/spouse_amount_claimed", "ca/eligible_dependant_amount_claimed"],
            },
            "produces": {"output": "ca/eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 30400 may be claimed beside line 30300",
            "params": {"minimum": "ca/schedule_5_line_30400_claim_allowed_minimum"},
            "consumes": {"count": "ca/eligible_dependant_claim_allowed"},
            "produces": {"output": "ca/eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {
                "amount": "ca/eligible_dependant_amount_claimed",
                "count": "ca/eligible_dependant_claim_allowed_checked",
            },
            "produces": {"output": "ca/eligible_dependant_amount_allowed"},
        },
    ]
