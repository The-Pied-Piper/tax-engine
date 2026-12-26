"""`nt428_credits_line_16_claim_check.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nt

PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt428_credits_line_16_claim_check.yaml"
)


def test_the_part_declares_the_claim_check() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    assert part["capabilities"] == [
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca-nt/nt428_line_16_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-nt/nt428_spouse_or_common_law_partner_amount_line_13",
                    "ca-nt/nt428_eligible_dependant_amount_line_16",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-nt/nt428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 16 may be claimed beside line 13",
            "params": {"minimum": "ca-nt/nt428_line_16_claim_allowed_minimum"},
            "consumes": {"count": "ca-nt/nt428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-nt/nt428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "amount": "ca-nt/nt428_eligible_dependant_amount_line_16",
                "count": "ca-nt/nt428_eligible_dependant_claim_allowed_checked",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca-nt/nt428_eligible_dependant_amount_allowed"},
        },
    ]
