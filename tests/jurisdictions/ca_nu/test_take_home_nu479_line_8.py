"""NU479 (2025) line 8, the basic credit: 2% of line 6, at most $1,500.

Form text (Form NU479, CRA 5014-TC): "Line 7: Applicable rate 2%" and "Line 8: Line 6 multiplied by
the percentage from line 7 Basic credit (maximum $1,500)". Line 6 copies line 5 and has no step;
line 7 is the printed rate, the `ca-nu/cost_of_living_credit_rate` dataset, and has no step. The
maximum is a ceiling on a computed amount (not a refusal): an apply_rate step multiplies line 5 by
the rate, rounded half-up to the cent, and the reference-8 core/capped_amount step takes the lesser
of that and the `ca-nu/cost_of_living_credit_maximum` dataset (1,500), so the credit reaches the
maximum at an adjusted net income of 75,000.

By hand (line 5 is the T1 net income at a salary-only filer): 19,835.00 x 2% = 396.70; 73,214.00 x
2% = 1,464.28; 77,054.00 x 2% = 1,541.08 so 1,500.00; 88,926.00 x 2% = 1,778.52 so 1,500.00. A
salary of 20,001.25 has net income 20,001.25 - 165.01 = 19,836.24 and 2% is 396.7248, rounded to
396.72. A salary of 80,000 has net income 80,000 - 678.00 - 348.00 = 78,974.00; a 25600 of 3,974
takes line 5 to exactly 75,000.00 and the credit to exactly 1,500.00, and 3,975 to 74,999.00 and
1,499.98.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nu import nu479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("salary", "line_5", "expected"),
    [
        ("20000", "19835.00", "396.70"),
        ("20001.25", "19836.24", "396.72"),
        ("74000", "73214.00", "1464.28"),
        ("78000", "77054.00", "1500.00"),
        ("90000", "88926.00", "1500.00"),
    ],
)
def test_line_8_is_2_percent_of_line_5_and_at_most_1500(
    tmp_path: Path, salary: str, line_5: str, expected: str
) -> None:
    assert s.net_income(D(salary)) == D(line_5)
    assert s.basic_credit(D(line_5)) == D(expected)
    result = s.sheet(tmp_path, salary)

    assert s.figure(result, s.LINE_5) == D(line_5)
    assert s.figure(result, s.LINE_8) == D(expected)


@pytest.mark.parametrize(
    ("line_25600", "line_5", "expected"),
    [("3974", "75000.00", "1500.00"), ("3975", "74999.00", "1499.98")],
)
def test_line_8_reaches_the_maximum_at_an_adjusted_net_income_of_75000(
    tmp_path: Path, line_25600: str, line_5: str, expected: str
) -> None:
    result = s.sheet(tmp_path, "80000", t1_25600=line_25600)

    assert s.figure(result, s.LINE_5) == D(line_5)
    assert s.figure(result, s.LINE_8) == D(expected)


def test_line_8_is_a_rate_step_over_line_5_then_a_cap_step() -> None:
    (rate_step,) = s.steps(name="core/apply_rate")
    (cap,) = s.steps(reference="8")

    assert rate_step["params"] == {"rate": s.RATE}
    assert rate_step["consumes"] == {"base": s.LINE_5}
    assert rate_step["unit"] == "ca/cad"
    assert cap["name"] == "core/capped_amount"
    assert cap["unit"] == "ca/cad"
    assert cap["params"] == {"cap": s.MAXIMUM}
    assert cap["consumes"] == {"base": rate_step["produces"]["output"]}
    assert cap["produces"] == {"output": s.LINE_8}
