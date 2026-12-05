"""NT479 (2025) line 16, line 14 plus line 15.

Form text (Form NT479, CRA 5012-TC): "Line 16: Line 14 plus line 15 =". One core/sum step over line
14 and line 15, rounded to the cent through `ca-nt/cent_rounding`. By hand: a single filer gives
350.00 + 0.00 = 350.00; a filer who answers line 15 with 1 gives 350.00 + 350.00 = 700.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(("line_15", "expected"), [(None, "350.00"), (0, "350.00"), (1, "700.00")])
def test_line_16_is_line_14_plus_line_15(
    tmp_path: Path, line_15: int | None, expected: str
) -> None:
    value = s.figure(s.sheet(tmp_path, "10000", line_15=line_15), s.LINE_16)

    assert value == D(expected)
    assert str(value) == expected


def test_line_16_is_one_sum_step_over_lines_14_and_15() -> None:
    (step,) = s.steps(reference="16")

    s.assert_step(
        step,
        name="core/sum",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"parts": [s.LINE_14, s.LINE_15]},
        produces={"output": s.LINE_16},
    )
