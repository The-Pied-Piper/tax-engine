"""NT479 (2025) line 7, the lower bound of the column line 5 falls in.

Form text (Form NT479, CRA 5012-TC): "Column 1: Line 5 is $12,000 or less / Column 2: Line 5 is more
than $12,000 but not more than $48,000 / Column 3: Line 5 is more than $48,000" and "Line 7: 0.00 |
12,000.00 | 48,000.00". One core/bracket_column_lower_bound step over line 5 on the
`ca-nt/cost_of_living_credit_brackets` schedule, as NT428 line 3 is. By hand: 10,000 gives a line 5
of 9,935.00 (column 1, 0.00), 14,000 gives 13,895.00 (column 2, 12,000.00) and 70,000 gives
69,335.00 (column 3, 48,000.00). Line 6 is "Amount from line 5 (all columns)", a copy with no step.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"), [("10000", "0.00"), ("14000", "12000.00"), ("70000", "48000.00")]
)
def test_line_7_is_the_printed_lower_bound_of_the_column_line_5_falls_in(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.derived(D(salary))[s.LINE_7] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_7)

    assert value == D(expected)
    assert str(value) == expected


def test_line_7_is_one_bracket_column_lower_bound_step_over_line_5() -> None:
    (step,) = s.steps(reference="7")

    assert step == {
        "name": "core/bracket_column_lower_bound",
        "reference": "7",
        "unit": "ca/cad",
        "params": {"schedule": s.BRACKETS},
        "consumes": {"base": s.LINE_5},
        "produces": {"output": s.LINE_7},
    }
