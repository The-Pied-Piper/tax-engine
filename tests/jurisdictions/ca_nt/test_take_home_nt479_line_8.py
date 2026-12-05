"""NT479 (2025) line 8, line 5 minus line 7, not below 0.

Form text (Form NT479, CRA 5012-TC): "Line 6 minus line 7 = line 8, "cannot be negative"", line 6
being "Amount from line 5 (all columns)". One core/subtract_not_below_zero step over line 5
(`amount`) and line 7 (`less`), rounded to the cent. By hand: 10,000 gives 9,935.00 - 0.00 =
9,935.00; 14,000 gives 13,895.00 - 12,000.00 = 1,895.00; 70,000 gives 69,335.00 - 48,000.00 =
21,335.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"), [("10000", "9935.00"), ("14000", "1895.00"), ("70000", "21335.00")]
)
def test_line_8_is_line_5_less_the_lower_bound(tmp_path: Path, salary: str, expected: str) -> None:
    assert s.derived(D(salary))[s.LINE_8] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_8)

    assert value == D(expected)
    assert str(value) == expected


def test_line_8_is_one_subtract_not_below_zero_step_over_lines_5_and_7() -> None:
    (step,) = s.steps(reference="8")

    assert step == {
        "name": "core/subtract_not_below_zero",
        "reference": "8",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {"amount": s.LINE_5, "less": s.LINE_7},
        "produces": {"output": s.LINE_8},
    }
