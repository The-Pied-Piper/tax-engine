"""NT479 (2025) line 11, the printed figure of the column line 5 falls in.

Form text (Form NT479, CRA 5012-TC): "Line 11: 0.00 | 312.00 | 762.00". One
core/bracket_column_tax_at_start step over line 5 on the `ca-nt/cost_of_living_credit_brackets`
schedule, as NT428 line 7 is: the printed figure, never computed from the rates. By hand: 10,000
gives 0.00, 14,000 gives 312.00 and 70,000 gives 762.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"), [("10000", "0.00"), ("14000", "312.00"), ("70000", "762.00")]
)
def test_line_11_is_the_printed_figure_of_the_column_line_5_falls_in(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.derived(D(salary))[s.LINE_11] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_11)

    assert value == D(expected)
    assert str(value) == expected


def test_line_11_is_one_bracket_column_tax_at_start_step_over_line_5() -> None:
    (step,) = s.steps(reference="11")

    assert step == {
        "name": "core/bracket_column_tax_at_start",
        "reference": "11",
        "unit": "ca/cad",
        "params": {"schedule": s.BRACKETS},
        "consumes": {"base": s.LINE_5},
        "produces": {"output": s.LINE_11},
    }
