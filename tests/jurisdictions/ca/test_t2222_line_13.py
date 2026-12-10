"""Form T2222 (2025) line 11 and line 13: "Line 11: Line 5 plus line 10" and "Line 13: Enter
whichever is less: amount from line 11 or line 12".

Line 11 is its own step (`t2222_line_11.yaml`, tested in `test_t2222_line_11.py`); line 13 reads
it. The form is composed by `tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, days, figure, steps, t2222, worksheets

D = Decimal

# salary: line 13. The 20% cap binds at 20,000 and 30,000; line 11 (8,030.00) at 70,000 and 200,000.
TABLE = [("20000", "3967.00"), ("30000", "5947.00"), ("70000", "8030.00"), ("200000", "8030.00")]


def test_line_13_is_the_lesser_of_line_11_and_line_12_in_order() -> None:
    assert steps("t2222_line_13.yaml") == [
        {
            "name": "core/lesser_of",
            "reference": "13",
            "unit": "ca/cad",
            "consumes": {"amounts": ["ca/t2222_line_11", "ca/t2222_line_12"]},
            "produces": {"output": "ca/t2222_line_13"},
        }
    ]


@pytest.mark.parametrize(("salary", "line_13"), TABLE)
def test_line_13_is_the_lesser_of_line_11_and_line_12(
    tmp_path: Path, salary: str, line_13: str
) -> None:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_line_13") == D(line_13)


def test_line_11_without_zone_b_is_line_5_so_line_13_follows_it(tmp_path: Path) -> None:
    # Line 4 of 1,500 makes line 5 6,530.00; the cap (13,867.00) does not bind at 70,000.
    sheet = t2222(worksheets(tmp_path, "70000", *days(365, 365), amount("ca/t2222_line_4", "1500")))

    assert figure(sheet, "ca/t2222_line_13") == figure(sheet, "ca/t2222_line_11") == D("6530.00")
