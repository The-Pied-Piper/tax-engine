"""Form T2222 (2025) line 15: "Enter the total from box B. Line 67560 multiplied by 50%".

The input is the box B total (`ca/t2222_box_b_total`, optional, left blank by a salary-only
caller); line 15 (`ca/t2222_line_15`) is computed by `core/apply_rate` over the
`ca/northern_travel_rate` dataset, a blank total read as 0. The form is composed by
`tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, figure, steps, t2222, worksheets

D = Decimal


def test_line_15_is_50_percent_of_the_box_b_total() -> None:
    (step,) = steps("t2222_line_15.yaml")

    # The blank rule is left to the implementer (a blank-0 rule on `base`, or a default of 0).
    step.pop("blank", None)
    assert step == {
        "name": "core/apply_rate",
        "reference": "15",
        "unit": "ca/cad",
        "params": {"rate": "ca/northern_travel_rate"},
        "consumes": {"base": "ca/t2222_box_b_total"},
        "produces": {"output": "ca/t2222_line_15"},
    }


@pytest.mark.parametrize(
    ("box_b", "expected"), [(None, "0.00"), ("1200", "600.00"), ("1200.01", "600.01")]
)
def test_line_15_is_half_the_box_b_total_and_0_when_blank(
    tmp_path: Path, box_b: str | None, expected: str
) -> None:
    given = () if box_b is None else (amount("ca/t2222_box_b_total", box_b),)
    sheet = t2222(worksheets(tmp_path, "70000", *given))

    assert figure(sheet, "ca/t2222_line_15") == D(expected)
