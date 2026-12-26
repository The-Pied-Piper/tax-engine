"""NT428 (2025) line 35's part: one record total of Schedule NT(S2) line 12.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 35 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule NT(S2))". Schedule NT(S2) line 12 says "Enter this
amount on line 58640 of your Form NT428", so the line is a core/record_total over that export. The
values are in `end_to_end/test_nt428_s2.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nt

PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt428_credits_line_35.yaml"
)


def test_the_part_is_one_record_total_of_schedule_nt_s2_line_12() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amounts transferred from your spouse or common-law partner",
            "reference": "35",
            "unit": "ca/cad",
            "consumes": {"records": "ca-nt/nt428_s2.nt428_s2_amounts_transferred_line_12"},
            "produces": {
                "output": "ca-nt/nt428_amounts_transferred_from_spouse_or_partner_line_35"
            },
        }
    ]
