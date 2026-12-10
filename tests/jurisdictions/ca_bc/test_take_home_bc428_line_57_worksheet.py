"""The two Worksheet BC428 donations part files (CRA 5010-D, "Line 58969 - Donations and gifts"):
their shape, one step per worksheet line, and the kind each worksheet line produces.

The figures are tested end to end in `end_to_end/test_return_donations_and_gifts_line_57.py`.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import tax_engine.jurisdictions.ca_bc
from tests.jurisdictions.ca_bc.support import british_columbia_kinds
from tests.kinds import non_negative

BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
FIRST = BC_PARTS / "bc428_line_57_worksheet_lines_1_to_6.yaml"
SECOND = BC_PARTS / "bc428_line_57_worksheet_lines_7_to_10.yaml"


def _steps(path: Path) -> list[dict[str, object]]:
    part = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert part["form"] == {"name": "ca-bc/bc428"}
    return list(part["capabilities"])


def _names(path: Path) -> list[object]:
    return [step["name"] for step in _steps(path)]


def test_lines_1_to_6_are_one_step_per_worksheet_line() -> None:
    assert _names(FIRST) == [
        "core/record_total",
        "core/credit_amount",
        "core/lesser_of",
        "core/subtract",
        "core/credit_amount",
        "core/subtract_not_below_zero",
    ]
    assert _steps(FIRST)[0]["consumes"] == {
        "records": "ca/schedule_9.donations_and_gifts_amount_line_12"
    }


def test_lines_7_to_10_end_in_the_sum_that_is_line_57() -> None:
    assert _names(SECOND) == [
        "core/lesser_of",
        "core/apply_rate",
        "core/subtract",
        "core/apply_rate",
        "core/apply_rate",
        "core/sum",
    ]
    last = _steps(SECOND)[-1]
    assert last["reference"] == "57"
    assert last["produces"] == {"output": "ca-bc/bc428_donations_and_gifts_line_57"}


@pytest.mark.parametrize("path", [FIRST, SECOND])
def test_every_step_produces_a_registered_amount_kind(path: Path) -> None:
    for step in _steps(path):
        produces = step["produces"]
        assert isinstance(produces, dict)
        kind = british_columbia_kinds().kind(produces["output"])
        assert kind.value_type.__name__ == "Decimal"
        assert non_negative(kind)
