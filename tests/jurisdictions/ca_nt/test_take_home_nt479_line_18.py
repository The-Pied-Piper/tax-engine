"""NT479 (2025) line 18, the spouse's basic credit, gated by the line 15 answer.

Form text (Form NT479, CRA 5012-TC): "Line 18 and line 62480: If you had a spouse or common-law
partner on December 31, 2025, enter the basic credit for self from their Form NT479. If not, enter
"0"." The amount entered (`ca-nt/nt479_spouse_basic_credit_entered`, an optional input, a blank
read as 0) is line 18 only when the line 15 answer says there was a spouse or common-law partner:
one core/times_count step multiplies it by the checked line 15 answer (1 or 0), titled as printed,
reference 18. By hand at a salary of 10,000: an amount of 258.31 gives line 18 = 258.31 with a line
15 answer of 1 and 0.00 with the answer blank or 0.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("line_15", "line_18", "expected"),
    [
        (1, "258.31", "258.31"),
        (1, None, "0.00"),
        (1, "0", "0.00"),
        (0, "258.31", "0.00"),
        (None, "258.31", "0.00"),
        (None, None, "0.00"),
    ],
)
def test_line_18_is_the_amount_entered_only_when_the_line_15_answer_is_1(
    tmp_path: Path, line_15: int | None, line_18: str | None, expected: str
) -> None:
    value = s.figure(s.sheet(tmp_path, "10000", line_15=line_15, line_18=line_18), s.LINE_18)

    assert value == D(expected)
    assert str(value) == expected


def test_line_18_is_the_entered_amount_times_the_checked_line_15_answer() -> None:
    (step,) = s.steps(reference="18")

    assert step == {
        "name": "core/times_count",
        "title": "Basic credit for self from the spouse's Form NT479",
        "reference": "18",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {
            "amount": s.LINE_18_INPUT,
            "count": "ca-nt/nt479_spouse_or_common_law_partner_checked_line_15",
        },
        "blank": {"amount": "0"},
        "produces": {"output": s.LINE_18},
    }
