"""MB479 (2025) line 10, computed from the real part files through the real engine.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt): "Line 10: Age credit for spouse or
common-law partner (if they were born in 1960 or earlier) Claim $113".
The credit claimed is the caller's input; guide 5007-PC's "Individuals who do not qualify" and the
spouse conditions of line 9 bar it, so the line is the claim times line 9's count (1, or 0 when a
bar applies or there was no spouse or common-law partner). The hand figures are asserted (not a CRA
example).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tests.federal_forms import form_parts
from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line

CLAIM = "ca-mb/mb479_age_credit_spouse_claim_line_10"
OUTPUT = "ca-mb/mb479_age_credit_spouse_line_10"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
# Line 9's count reads line 7's six answers, which line 7 and the lines it reads also use.
PARTS = (
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
    "mb479_line_9_inputs.yaml",
    "mb479_line_9.yaml",
    "mb479_line_12_inputs.yaml",
)


def _line_10(tmp_path: Path, given: dict[str, str]) -> str:
    return str(
        compute_line(
            tmp_path,
            "mb479_line_10.yaml",
            {},
            OUTPUT,
            extra_parts=(
                *form_parts("t1_lines_copied_by_provinces"),
                *(MB_PARTS / name for name in PARTS),
                MB_PARTS / "mb479_line_11.yaml",
            ),
            outputs=(
                "ca-mb/mb479_basic_credit_line_7",
                "ca-mb/mb479_homeowners_affordability_credit_line_28",
                "ca-mb/mb479_basic_credit_spouse_line_9",
                "ca-mb/mb479_disability_credit_spouse_line_11",
            ),
            part_inputs=given,
            form_name="ca-mb/mb479",
        )
    )


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ({SPOUSE: "1", CLAIM: "113"}, "113.00"),
        ({SPOUSE: "1"}, "0.00"),
        ({SPOUSE: "0", CLAIM: "113"}, "0.00"),
        ({SPOUSE: "1", CLAIM: "113", "ca-mb/mb479_spouse_claiming_credit_line_7": "1"}, "0.00"),
        (
            {
                SPOUSE: "1",
                CLAIM: "113",
                "ca-mb/mb479_spouse_confined_to_institution_line_9": "1",
            },
            "0.00",
        ),
    ],
)
def test_line_10_is_the_claim_unless_a_bar_applies(
    tmp_path: Path, given: dict[str, str], expected: str
) -> None:
    assert _line_10(tmp_path, given) == expected


def test_the_part_is_one_product_of_the_claim_by_line_9s_count() -> None:
    part = yaml.safe_load((MB_PARTS / "mb479_line_10.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["capabilities"] == [
        {
            "name": "core/times_count",
            "title": "Age credit for spouse or common-law partner",
            "reference": "10",
            "unit": "ca/cad",
            "params": {"rounding": "ca-mb/cent_rounding"},
            "consumes": {
                "amount": CLAIM,
                "count": "ca-mb/mb479_basic_credit_spouse_exclusions_count_line_9",
            },
            "blank": {"amount": "0"},
            "produces": {"output": OUTPUT},
        }
    ]
