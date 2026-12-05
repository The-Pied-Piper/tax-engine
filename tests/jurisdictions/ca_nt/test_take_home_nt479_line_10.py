"""NT479 (2025) line 10, line 8 multiplied by the percentage from line 9.

Form text (Form NT479, CRA 5012-TC): "Line 10: Line 8 multiplied by the percentage from line 9". One
core/multiply_by_rate step over line 8 (`base`) and line 9 (`rate`), rounded half-up to the cent
through `ca-nt/cent_rounding` (the form states no rounding rule). By hand: 10,000 gives 9,935.00 x
2.6% = 258.31 exactly; 14,000 gives 1,895.00 x 1.25% = 23.6875, printed 23.69; 20,000 gives
7,835.00 x 1.25% = 97.9375, printed 97.94; 70,000 gives 21,335.00 x 1% = 213.35.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("10000", "258.31"), ("14000", "23.69"), ("20000", "97.94"), ("70000", "213.35")],
)
def test_line_10_is_line_8_times_the_line_9_rate_rounded_half_up_to_the_cent(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.derived(D(salary))[s.LINE_10] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_10)

    assert value == D(expected)
    assert str(value) == expected


def test_line_10_is_one_multiply_by_rate_step_over_lines_8_and_9() -> None:
    (step,) = s.steps(reference="10")

    assert step == {
        "name": "core/multiply_by_rate",
        "reference": "10",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {"base": s.LINE_8, "rate": s.LINE_9},
        "produces": {"output": s.LINE_10},
    }
