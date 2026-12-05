"""NT479 (2025) line 20, the cost of living tax credit supplement, with the under-18 gate.

Form text (Form NT479, CRA 5012-TC): "If you were under 18 years of age on December 31, 2025, enter
"0" on line 20 and continue on line 21." and "Line 20 and line 62490: Line 16 minus line 19 (if
negative, enter "0") Cost of living tax credit supplement =". Three steps, as BC479 line 9: step a
(not a line of the form) is core/subtract_not_below_zero of line 16 and line 19; step b is
core/first_record_count over the T1's `age_18_or_older` flag (worked out from the optional year of
birth; blank passes on and is read as 1, so a request without a year claims in full); step c is
core/times_count of the two, the printed line 20. By hand at a salary of 10,000: line 13 is 258.31,
line 16 is 350.00, line 19 is 258.31, so line 20 is 91.69 for a filer 18 or older and 0.00 for one
born in 2010. At 20,000 line 19 (409.94) exceeds line 16 (350.00) and line 20 is 0.00. With a
spouse (line 15 answer 1, line 18 of 258.31): line 16 is 700.00, line 19 is 516.62, line 20 is
183.38.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize("birth_year", [None, 1961, 2007])
def test_line_20_is_line_16_less_line_19_for_a_filer_18_or_older_or_with_no_year(
    tmp_path: Path, birth_year: int | None
) -> None:
    assert s.derived(D("10000"))[s.LINE_20] == D("91.69")
    value = s.figure(s.sheet(tmp_path, "10000", birth_year=birth_year), s.LINE_20)

    assert value == D("91.69")
    assert str(value) == "91.69"


@pytest.mark.parametrize("birth_year", [2008, 2010])
def test_line_20_is_0_for_a_filer_under_18_at_the_end_of_2025(
    tmp_path: Path, birth_year: int
) -> None:
    value = s.figure(s.sheet(tmp_path, "10000", birth_year=birth_year), s.LINE_20)

    assert value == D("0.00")
    assert str(value) == "0.00"


def test_line_20_is_0_when_line_19_exceeds_line_16(tmp_path: Path) -> None:
    value = s.figure(s.sheet(tmp_path, "20000"), s.LINE_20)

    assert value == D("0.00")
    assert str(value) == "0.00"


def test_line_20_with_a_spouse_is_line_16_less_line_19(tmp_path: Path) -> None:
    result = s.sheet(tmp_path, "10000", line_15=1, line_18="258.31")

    assert s.figure(result, s.LINE_16) == D("700.00")
    assert s.figure(result, s.LINE_19) == D("516.62")
    assert s.figure(result, s.LINE_20) == D("183.38")


def test_the_part_subtracts_reads_the_flag_and_multiplies_them() -> None:
    before = s.steps(name="core/subtract_not_below_zero", reference=None)
    (subtract,) = [step for step in before if step["consumes"].get("amount") == s.LINE_16]
    (flag,) = s.steps(name="core/first_record_count")
    (line,) = s.steps(reference="20")

    s.assert_step(
        subtract,
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"amount": s.LINE_16, "less": s.LINE_19},
        produces={"output": "ca-nt/nt479_supplement_before_age_condition"},
    )
    assert "reference" not in subtract
    s.assert_step(
        flag,
        consumes={"records": "ca/t1_lines_copied_by_provinces.age_18_or_older"},
        blank={"records": {"ca/age_18_or_older": "pass_on"}},
        produces={"output": "ca-nt/nt479_age_18_or_older"},
    )
    assert line == {
        "name": "core/times_count",
        "title": "Cost of living tax credit supplement",
        "reference": "20",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {
            "amount": "ca-nt/nt479_supplement_before_age_condition",
            "count": "ca-nt/nt479_age_18_or_older",
        },
        "blank": {"count": "1"},
        "produces": {"output": s.LINE_20},
    }
