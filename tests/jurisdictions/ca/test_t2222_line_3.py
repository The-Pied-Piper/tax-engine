"""Form T2222 (2025) line 3: "Line 1 plus line 2".

The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import days, figure, steps, t2222, worksheets

D = Decimal


def test_line_3_adds_lines_1_and_2() -> None:
    assert steps("t2222_line_3.yaml") == [
        {
            "name": "core/sum",
            "reference": "3",
            "unit": "ca/cad",
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_1", "ca/t2222_line_2"]},
            "produces": {"output": "ca/t2222_line_3"},
        }
    ]


@pytest.mark.parametrize(
    ("line_1", "line_2", "expected"),
    [(365, 365, "8030.00"), (200, 100, "3300.00"), (365, 0, "4015.00")],
)
def test_line_3_is_line_1_plus_line_2(
    tmp_path: Path, line_1: int, line_2: int, expected: str
) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(line_1, line_2)))

    assert figure(sheet, "ca/t2222_line_3") == D(expected)
