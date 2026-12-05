"""NT479 (2025) line 9, the rate of the column line 5 falls in.

Form text (Form NT479, CRA 5012-TC): "Line 9: Rate 2.6% | 1.25% | 1%". One
core/bracket_column_rate step over line 5 on the `ca-nt/cost_of_living_credit_brackets` schedule,
titled "Rate", as NT428 line 5 is. By hand: 10,000 gives 0.026, 14,000 gives 0.0125 and 70,000
gives 0.01.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"), [("10000", "0.026"), ("14000", "0.0125"), ("70000", "0.01")]
)
def test_line_9_is_the_printed_rate_of_the_column_line_5_falls_in(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.derived(D(salary))[s.LINE_9] == D(expected)

    assert s.figure(s.sheet(tmp_path, salary), s.LINE_9) == D(expected)


def test_line_9_is_one_titled_bracket_column_rate_step_over_line_5() -> None:
    (step,) = s.steps(reference="9")

    assert step == {
        "name": "core/bracket_column_rate",
        "title": "Rate",
        "reference": "9",
        "params": {"schedule": s.BRACKETS},
        "consumes": {"base": s.LINE_5},
        "produces": {"output": s.LINE_9},
    }
