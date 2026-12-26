"""NU428 (2025) line 36's part: one record total of Schedule NU(S2) line 13.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 36 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule NU(S2))". Schedule NU(S2) line 13 says "Enter this
amount on line 58640 of your Form NU428", so the line is a core/record_total over that export. The
values are in `end_to_end/test_nu428_s2.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu

PART = (
    Path(tax_engine.jurisdictions.ca_nu.__file__).parent
    / "manifests"
    / "2025"
    / "nu428_credits_line_36.yaml"
)


def test_the_part_is_one_record_total_of_schedule_nu_s2_line_13() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amounts transferred from your spouse or common-law partner",
            "reference": "36",
            "unit": "ca/cad",
            "consumes": {"records": "ca-nu/nu428_s2.nu428_s2_amounts_transferred_line_13"},
            "produces": {
                "output": "ca-nu/nu428_amounts_transferred_from_spouse_or_partner_line_36"
            },
        }
    ]
