"""Form T2222 (2025) line 16: "Line 14 plus line 15".

Line 14 is an optional input (Amount A of Chart B) and line 15 is computed from the box B total; a
blank line 14 is read as 0, and line 15 is never blank. The form is composed by
`tests/t2222_support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, figure, steps, t2222, worksheets

D = Decimal


def test_line_16_adds_line_14_read_as_0_when_blank_and_line_15() -> None:
    (step,) = steps("t2222_line_16.yaml")

    assert step["name"] == "core/sum"
    assert step["reference"] == "16"
    assert step["params"] == {"rounding": "ca/cent_rounding"}
    assert step["consumes"] == {"parts": ["ca/t2222_line_14", "ca/t2222_line_15"]}
    assert step["produces"] == {"output": "ca/t2222_line_16"}
    assert step["blank"]["ca/t2222_line_14"] == "0"


@pytest.mark.parametrize(
    ("line_14", "box_b", "expected"),
    [
        (None, None, "0.00"),
        ("1200", None, "1200.00"),
        (None, "1200", "600.00"),
        ("1200", "1200", "1800.00"),
    ],
)
def test_line_16_is_line_14_plus_line_15(
    tmp_path: Path, line_14: str | None, box_b: str | None, expected: str
) -> None:
    given = [
        amount(name, text)
        for name, text in (("ca/t2222_line_14", line_14), ("ca/t2222_box_b_total", box_b))
        if text is not None
    ]
    sheet = t2222(worksheets(tmp_path, "70000", *given))

    assert figure(sheet, "ca/t2222_line_16") == D(expected)
