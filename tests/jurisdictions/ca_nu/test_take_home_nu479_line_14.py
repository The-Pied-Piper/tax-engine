"""NU479 (2025) line 14, the total cost of living tax credit.

Form text (Form NU479, CRA 5014-TC): "Line 14: Line 8 plus line 13 Total cost of living tax
credit". One core/sum step over lines 8 and 13, rounded to the cent.

By hand (line 5 at a salary-only filer): 70,000 has line 8 of 1,386.70 (2% of 69,335.00) and, for a
single parent, line 13 of 186.70, so 1,573.40; 80,000 has line 8 of 1,500.00 (2% of 78,974.00 is
1,579.48, capped) and line 13 of 255.12, so 1,755.12; without the single-parent answers line 13 is
0.00 and line 14 is line 8.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nu import nu479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "parent", "line_8", "line_13", "expected"),
    [
        ("70000", 1, "1386.70", "186.70", "1573.40"),
        ("80000", 1, "1500.00", "255.12", "1755.12"),
        ("80000", None, "1500.00", "0.00", "1500.00"),
    ],
)
def test_line_14_is_line_8_plus_line_13(
    tmp_path: Path, salary: str, parent: int | None, line_8: str, line_13: str, expected: str
) -> None:
    result = s.sheet(tmp_path, salary, parent=parent, partner=0, exports=s.SUPPLEMENT_LINES)

    assert s.figure(result, s.LINE_8) == D(line_8)
    assert s.figure(result, s.LINE_13) == D(line_13)
    value = s.figure(result, s.LINE_14)
    assert value == D(expected)
    assert str(value) == expected


def test_line_14_is_one_sum_step_over_lines_8_and_13() -> None:
    (step,) = s.steps(reference="14")

    assert step == {
        "name": "core/sum",
        "title": "Total cost of living tax credit",
        "reference": "14",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {"parts": [s.LINE_8, s.LINE_13]},
        "produces": {"output": s.LINE_14},
    }
