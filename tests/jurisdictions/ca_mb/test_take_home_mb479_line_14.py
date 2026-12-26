"""MB479 (2025) line 14 box B, computed from the real part files through the real engine.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt):
"Line 14: Number of disability claims Line 60950 multiplied by $113 =".
The count in box A comes in as an input of a header made up here, and the real
`mb479_line_14_amount.yaml` and `mb479_line_14.yaml` are loaded beside it.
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
INPUT = "ca-mb/mb479_disability_claims_number_line_14"
EXCLUSIONS = "ca-mb/mb479_personal_tax_credit_exclusions_count"
OUTPUT = "ca-mb/mb479_disability_credit_line_14"


@pytest.mark.parametrize(
    ("count", "expected"),
    [("1", "113.00"), ("2", "226.00"), ("3", "339.00"), ("0", "0.00")],
)
def test_line_14(tmp_path: Path, count: str, expected: str) -> None:
    value = compute_line(
        tmp_path,
        "mb479_line_14.yaml",
        {INPUT: count, EXCLUSIONS: "1"},
        OUTPUT,
        extra_parts=(
            MB_PARTS / "mb479_line_14_amount.yaml",
            MB_PARTS / "mb479_line_14_dependants_inputs.yaml",
        ),
        form_name="ca-mb/mb479",
    )

    assert value == D(expected)


def test_a_non_qualifying_condition_bars_the_line(tmp_path: Path) -> None:
    value = compute_line(
        tmp_path,
        "mb479_line_14.yaml",
        {INPUT: "2", EXCLUSIONS: "0"},
        OUTPUT,
        extra_parts=(
            MB_PARTS / "mb479_line_14_amount.yaml",
            MB_PARTS / "mb479_line_14_dependants_inputs.yaml",
        ),
        form_name="ca-mb/mb479",
    )

    assert value == D("0.00")


def test_a_fraction_of_a_claim_is_refused_and_a_whole_number_is_read() -> None:
    kind = manitoba_kinds().kind(INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
