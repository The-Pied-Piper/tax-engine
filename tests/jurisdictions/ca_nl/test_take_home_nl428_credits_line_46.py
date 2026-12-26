"""NL428 (2025) line 46's part: one record total of Schedule NL(S2) line 12.

Form text (Form NL428, CRA 5001-C): "Line 46 and line 58640: Amounts transferred from your spouse
or common-law partner (attach Schedule NL(S2))". Schedule NL(S2) line 12 says "Enter this amount
on line 58640 of your Form NL428", so the line is a core/record_total over that export. The
values are in `end_to_end/test_nl428_s2.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nl

PART = (
    Path(tax_engine.jurisdictions.ca_nl.__file__).parent
    / "manifests"
    / "2025"
    / "nl428_credits_line_46.yaml"
)


def test_the_part_is_one_record_total_of_schedule_nl_s2_line_12() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-nl/nl428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amounts transferred from your spouse or common-law partner",
            "reference": "46",
            "unit": "ca/cad",
            "consumes": {"records": "ca-nl/nl428_s2.nl428_s2_amounts_transferred_line_12"},
            "produces": {
                "output": (
                    "ca-nl/nl428_amounts_transferred_from_your_spouse_or_common_law_partner_line_46"
                )
            },
        }
    ]
