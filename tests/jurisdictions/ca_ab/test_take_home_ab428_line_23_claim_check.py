"""`ab428_line_23_claim_check.yaml`: what the part declares, as Schedule 5's claim check does.

Form text (Schedule 5, CRA 5000-S5-25E.txt, line 30400): "If you did not claim an amount on line
30300 of your return, you may be able to claim the amount for one eligible dependant". The refusal
itself is tested end to end, in `end_to_end/test_return_alberta_eligible_dependant_amount.py`.
"""

from __future__ import annotations

from typing import Any

import yaml

from tests.jurisdictions.ca_ab.conftest import ALBERTA_PARTS

PART = ALBERTA_PARTS / "ab428_line_23_claim_check.yaml"


def test_the_part_declares_the_claim_check() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-ab/ab428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/sum",
            "title": "Spouse or common-law partner amount",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ab/cent_rounding"},
            "consumes": {"parts": ["ca-ab/ab428_spouse_amount_line_20"]},
            "blank": {"ca-ab/ab428_spouse_amount_line_20": "0"},
            "produces": {"output": "ca-ab/ab428_spouse_amount_claimed"},
        },
        {
            "name": "core/sum",
            "title": "Amount for an eligible dependant",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ab/cent_rounding"},
            "consumes": {"parts": ["ca-ab/ab428_eligible_dependant_amount_line_23"]},
            "blank": {"ca-ab/ab428_eligible_dependant_amount_line_23": "0"},
            "produces": {"output": "ca-ab/ab428_eligible_dependant_amount_claimed"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 23 may be claimed beside line 20",
            "params": {"conditions": "ca-ab/ab428_line_23_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-ab/ab428_spouse_amount_claimed",
                    "ca-ab/ab428_eligible_dependant_amount_claimed",
                ],
            },
            "produces": {"output": "ca-ab/ab428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 23 may be claimed beside line 20",
            "params": {"minimum": "ca-ab/ab428_line_23_claim_allowed_minimum"},
            "consumes": {"count": "ca-ab/ab428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-ab/ab428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ab/cent_rounding"},
            "consumes": {
                "amount": "ca-ab/ab428_eligible_dependant_amount_claimed",
                "count": "ca-ab/ab428_eligible_dependant_claim_allowed_checked",
            },
            "produces": {"output": "ca-ab/ab428_eligible_dependant_amount_allowed"},
        },
    ]
