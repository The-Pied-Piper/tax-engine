"""NT479 (2025) line 13, the basic credit for self: line 12 or $942, whichever applies.

Form text (Form NT479, CRA 5012-TC): "If your adjusted net income from line 5 is $66,000 or more,
enter $942 on line 13. If not, use the amount from line 5 to complete the appropriate column
below." and "Line 13 and line 62460: Enter the amount from line 12 or $942, whichever applies.
Basic credit for self (maximum $942)". One core/capped_amount step over line 12 with the
`ca-nt/cost_of_living_credit_maximum` dataset (942), titled "Basic credit for self". Column 3
reaches 942.00 at exactly 66,000, so the cap is the "$66,000 or more" rule. By hand: 10,000 gives
258.31; 14,000 gives 335.69; 70,000 gives 975.35 capped to 942.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"), [("10000", "258.31"), ("14000", "335.69"), ("70000", "942.00")]
)
def test_line_13_is_line_12_or_the_maximum_whichever_is_less(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.derived(D(salary))[s.LINE_13] == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_13)

    assert value == D(expected)
    assert str(value) == expected


def test_line_13_is_one_capped_amount_step_over_line_12() -> None:
    (step,) = s.steps(reference="13")

    assert step == {
        "name": "core/capped_amount",
        "title": "Basic credit for self",
        "reference": "13",
        "unit": "ca/cad",
        "params": {"cap": s.MAXIMUM},
        "consumes": {"base": s.LINE_12},
        "produces": {"output": s.LINE_13},
    }
