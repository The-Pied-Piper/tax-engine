"""MB479 (2025) line 16 box B, computed from the real part files through the real engine.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt):
"Line 16: Number of dependent children Line 60999 multiplied by $26 =".
The count in box A and the higher net income claim come in as inputs of a header made up here,
and the real `mb479_line_16_amount.yaml` and `mb479_line_16.yaml` are loaded beside it.
The hand figures are asserted (not a CRA example).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line
from tests.jurisdictions.ca_mb.support import manitoba_kinds

D = Decimal
INPUT = "ca-mb/mb479_dependent_children_number_line_16"
EXCLUSIONS = "ca-mb/mb479_basic_credit_exclusions_count_line_7"
CLAIM = "ca-mb/mb479_higher_income_claim_family_tax_benefit"
OUTPUT = "ca-mb/mb479_dependent_children_credit_line_16"


@pytest.mark.parametrize(
    ("count", "expected"),
    [("1", "26.00"), ("2", "52.00"), ("3", "78.00"), ("0", "0.00")],
)
def test_line_16(tmp_path: Path, count: str, expected: str) -> None:
    value = compute_line(
        tmp_path,
        "mb479_line_16.yaml",
        {INPUT: count, EXCLUSIONS: "1", CLAIM: "1"},
        OUTPUT,
        extra_parts=(
            MB_PARTS / "mb479_line_16_amount.yaml",
            MB_PARTS / "mb479_line_16_dependants_inputs.yaml",
        ),
        form_name="ca-mb/mb479",
    )

    assert value == D(expected)


def test_a_non_qualifying_condition_bars_the_line(tmp_path: Path) -> None:
    value = compute_line(
        tmp_path,
        "mb479_line_16.yaml",
        {INPUT: "2", EXCLUSIONS: "0", CLAIM: "1"},
        OUTPUT,
        extra_parts=(
            MB_PARTS / "mb479_line_16_amount.yaml",
            MB_PARTS / "mb479_line_16_dependants_inputs.yaml",
        ),
        form_name="ca-mb/mb479",
    )

    assert value == D("0.00")


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = manitoba_kinds().kind(INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
