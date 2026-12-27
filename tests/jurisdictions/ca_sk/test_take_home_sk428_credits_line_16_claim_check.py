"""`sk428_credits_line_16_claim_check.yaml`: what the part declares, as the form prints it.

Guide 5008-PC, line 58160: "You can claim this amount if the rules are met for claiming the amount
on line 30400 of your return". Federal Schedule 5 line 30400 allows the amount only where line
30300 is not claimed; these steps apply that to SK428 lines 13 and 16.
"""

from __future__ import annotations

from typing import Any

import yaml

from tests.jurisdictions.ca_sk import sk428_credits_support as s

PART = s.SK_PARTS / "sk428_credits_line_16_claim_check.yaml"


def test_the_part_declares_the_claim_check() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-sk/sk428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-sk/sk428_line_16_spouse_or_common_law_partner"},
        },
        {
            "name": "core/first_record_count",
            "title": "Living with, supporting, or being supported by your spouse or "
            "common-law partner",
            "consumes": {"records": "ca/schedule_5.partner_lived_with_supported_or_supported_by"},
            "blank": {"records": {"ca/partner_lived_with_supported_or_supported_by": "pass_on"}},
            "produces": {
                "output": "ca-sk/sk428_line_16_partner_lived_with_supported_or_supported_by"
            },
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Living with, supporting, or being supported by your spouse or "
            "common-law partner, checked",
            "consumes": {
                "count": "ca-sk/sk428_line_16_partner_lived_with_supported_or_supported_by"
            },
            "blank": {"count": "1"},
            "produces": {
                "output": "ca-sk/sk428_line_16_partner_lived_with_supported_or_supported_by_checked"
            },
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca-sk/eligible_dependant_claim_conditions"},
            "consumes": {
                "counts": [
                    "ca-sk/sk428_line_16_spouse_or_common_law_partner",
                    "ca-sk/sk428_line_16_partner_lived_with_supported_or_supported_by_checked",
                ],
                "amounts": [
                    "ca-sk/sk428_spouse_amount_line_13",
                    "ca-sk/sk428_eligible_dependant_amount_line_16",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 16 may be claimed beside line 13",
            "params": {"minimum": "ca-sk/eligible_dependant_claim_allowed_minimum"},
            "consumes": {"count": "ca-sk/sk428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-sk/cent_rounding"},
            "consumes": {
                "amount": "ca-sk/sk428_eligible_dependant_amount_line_16",
                "count": "ca-sk/sk428_eligible_dependant_claim_allowed_checked",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_amount_allowed"},
        },
    ]
