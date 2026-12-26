"""MB479 (2025) line 12, computed from the real part files through the real engine.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt): "Line 12 and line 60900: Add lines 9 to 11."
Line 9 is built from the T1's spouse answer (the real `mb479_line_9.yaml` over the real T1 lines
copied by provinces form); lines 10 and 11 are optional inputs of a part
(`mb479_line_12_inputs.yaml`). They are loaded beside the real `mb479_line_12.yaml` under a header
made up here. A line 10 or 11 left blank is read as 0, and the sum is rounded half-up to the cent.
The hand figures are asserted (not a CRA example).
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tests.federal_forms import form_parts
from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line

FILE = "mb479_line_12.yaml"
# Line 9 reads line 7's one claim per couple answer, which line 7 and the lines it reads also use.
LINE_7_PARTS = (
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
)
OUTPUT = "ca-mb/mb479_spouse_credits_line_12"
LINE_9 = "ca-mb/mb479_basic_credit_spouse_line_9"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_10 = "ca-mb/mb479_age_credit_spouse_line_10"
LINE_11 = "ca-mb/mb479_disability_credit_spouse_line_11"
CLAIM_10 = "ca-mb/mb479_age_credit_spouse_claim_line_10"
CLAIM_11 = "ca-mb/mb479_disability_credit_spouse_claim_line_11"
EXCLUSIONS = "ca-mb/mb479_personal_tax_credit_exclusions_count"


def _line_12(tmp_path: Path, given: dict[str, str]) -> str:
    value = compute_line(
        tmp_path,
        FILE,
        {EXCLUSIONS: "1"},
        OUTPUT,
        extra_parts=(
            *form_parts("t1_lines_copied_by_provinces"),
            *(MB_PARTS / name for name in LINE_7_PARTS),
            MB_PARTS / "mb479_line_9_inputs.yaml",
            MB_PARTS / "mb479_line_9.yaml",
            MB_PARTS / "mb479_line_12_inputs.yaml",
            MB_PARTS / "mb479_line_10.yaml",
            MB_PARTS / "mb479_line_11.yaml",
            MB_PARTS / "mb479_line_10.yaml",
            MB_PARTS / "mb479_line_11.yaml",
        ),
        outputs=(
            "ca-mb/mb479_basic_credit_line_7",
            "ca-mb/mb479_homeowners_affordability_credit_line_28",
        ),
        part_inputs=given,
        form_name="ca-mb/mb479",
    )
    return str(value)


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ({}, "0.00"),
        ({SPOUSE: "1"}, "195.00"),
        ({SPOUSE: "0"}, "0.00"),
        ({CLAIM_10: "113"}, "113.00"),
        ({CLAIM_11: "113"}, "113.00"),
        ({SPOUSE: "1", CLAIM_11: "113"}, "308.00"),
        ({SPOUSE: "1", CLAIM_10: "113", CLAIM_11: "113"}, "421.00"),
        ({CLAIM_10: "0.005"}, "0.01"),
    ],
)
def test_line_12_adds_lines_9_to_11(tmp_path: Path, given: dict[str, str], expected: str) -> None:
    assert _line_12(tmp_path, given) == expected


def test_the_part_is_one_sum_step_of_lines_9_to_11() -> None:
    part = yaml.safe_load((MB_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    (step,) = part["capabilities"]
    assert list(step) == [
        "name",
        "title",
        "reference",
        "unit",
        "params",
        "consumes",
        "produces",
    ]
    assert step == {
        "name": "core/sum",
        "title": "Spouse or common-law partner credits",
        "reference": "12",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {"parts": [LINE_9, LINE_10, LINE_11]},
        "produces": {"output": OUTPUT},
    }
