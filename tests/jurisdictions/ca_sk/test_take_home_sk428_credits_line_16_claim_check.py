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
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca-sk/eligible_dependant_claim_conditions"},
            "consumes": {
                "counts": [],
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
            "params": {"minimum": "ca/schedule_5_line_30400_claim_allowed_minimum"},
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
