"""NT479 (2025) line 21, line 13 plus line 20: the Northwest Territories credit.

Form text (Form NT479, CRA 5012-TC): "Line 21 and line 62510: Line 13 plus line 20 Enter this amount
on line 47900 of your return. Northwest Territories credit (maximum $942)". One core/sum step over
line 13 and line 20, rounded to the cent, titled "Northwest Territories credit". By hand, the
ticket's table: 3,500 gives 91.00 + 259.00 = 350.00; 10,000 gives 258.31 + 91.69 = 350.00; 14,000
gives 335.69 + 14.31 = 350.00; 20,000 gives 409.94 + 0.00; 30,000 gives 533.69 + 0.00; 70,000 gives
942.00 + 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        ("3500", "350.00"),
        ("10000", "350.00"),
        ("14000", "350.00"),
        ("20000", "409.94"),
        ("30000", "533.69"),
        ("70000", "942.00"),
    ],
)
def test_line_21_is_line_13_plus_line_20(tmp_path: Path, salary: str, expected: str) -> None:
    assert s.derived(D(salary))[s.LINE_21] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_21)

    assert value == D(expected)
    assert str(value) == expected


def test_line_21_is_one_titled_sum_step_over_lines_13_and_20() -> None:
    (step,) = s.steps(reference="21")

    assert step == {
        "name": "core/sum",
        "title": "Northwest Territories credit",
        "reference": "21",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {"parts": [s.LINE_13, s.LINE_20]},
        "produces": {"output": s.LINE_21},
    }
