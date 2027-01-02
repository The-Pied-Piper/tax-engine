"""NT479 (2025) line 16, line 14 plus line 15.

Form text (Form NT479, CRA 5012-TC): "Line 16: Line 14 plus line 15 =". One core/sum step over line
14 and line 15, rounded to the cent through `ca-nt/cent_rounding`. By hand: a single filer gives
350.00 + 0.00 = 350.00; a filer with a spouse or common-law partner gives 350.00 + 350.00 = 700.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("spouse", "partner_net_income", "expected"), [(None, None, "350.00"), (1, "0", "700.00")]
)
def test_line_16_is_line_14_plus_line_15(
    tmp_path: Path, spouse: int | None, partner_net_income: str | None, expected: str
) -> None:
    result = s.sheet(tmp_path, "10000", spouse=spouse, partner_net_income=partner_net_income)
    value = s.figure(result, s.LINE_16)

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
