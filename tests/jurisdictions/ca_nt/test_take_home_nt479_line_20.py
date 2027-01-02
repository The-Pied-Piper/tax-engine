"""NT479 (2025) line 20, the cost of living tax credit supplement, with its two conditions.

Form text (Form NT479, CRA 5012-TC): "If you were under 18 years of age on December 31, 2025, enter
"0" on line 20 and continue on line 21.", "If your spouse or common-law partner claimed the
supplement for your family, enter "0" on line 20 and continue on line 21." and "Line 20 and line
62490: Line 16 minus line 19 (if negative, enter "0") Cost of living tax credit supplement =". Five
steps: a (not a line of the form) is core/subtract_not_below_zero of line 16 and line 19; b is
core/first_record_count over the T1's `age_18_or_older` flag (worked out from the optional year of
birth; blank passes on and is read as 1, so a request without a year claims in full); c is
ca/yes_or_no_count over the optional answer `ca-nt/nt479_spouse_claimed_supplement` (blank 0,
above 1 refused); d is ca/count_by_conditions over the flag and the checked answer with the
`ca-nt/nt479_line_20_conditions` dataset (0 when under 18 or the spouse claimed it, else 1); e is
core/times_count of a and d, the printed line 20. By hand at a salary of 10,000: line 13 is 258.31,
line 16 is 350.00, line 19 is 258.31, so line 20 is 91.69 for a filer 18 or older and 0.00 for one
born in 2010. At 20,000 line 19 (409.94) exceeds line 16 (350.00) and line 20 is 0.00. With a
spouse (partner net income 9,935.00, so line 18 is 258.31): line 16 is 700.00, line 19 is 516.62,
line 20 is 183.38. If the spouse claimed it (answer 1) line 20 is 0.00 and line 21 is line 13.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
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
    result = s.sheet(tmp_path, "10000", spouse=1, partner_net_income="9935")

    assert s.figure(result, s.LINE_16) == D("700.00")
    assert s.figure(result, s.LINE_19) == D("516.62")
    assert s.figure(result, s.LINE_20) == D("183.38")


@pytest.mark.parametrize("claimed", [None, 0])
def test_line_20_is_unchanged_when_the_spouse_did_not_claim_it(
    tmp_path: Path, claimed: int | None
) -> None:
    result = s.sheet(tmp_path, "10000", spouse=1, partner_net_income="9935", spouse_claimed=claimed)

    assert s.figure(result, s.LINE_20) == D("183.38")


def test_line_20_is_0_when_the_spouse_claimed_it_and_line_21_is_line_13(tmp_path: Path) -> None:
    assert s.derived(D("10000"), spouse=True, spouse_claimed=True)[s.LINE_20] == D("0.00")
    result = s.sheet(tmp_path, "10000", spouse=1, partner_net_income="9935", spouse_claimed=1)

    assert s.figure(result, s.LINE_16) == D("700.00")
    assert s.figure(result, s.LINE_19) == D("516.62")
    value = s.figure(result, s.LINE_20)
    assert value == D("0.00")
    assert str(value) == "0.00"
    assert s.figure(result, s.LINE_21) == s.figure(result, s.LINE_13) == D("258.31")


def test_line_20_is_0_when_under_18_whether_or_not_the_spouse_claimed_it(tmp_path: Path) -> None:
    for claimed in (None, 0, 1):
        result = s.sheet(tmp_path / str(claimed), "10000", birth_year=2010, spouse_claimed=claimed)

        assert s.figure(result, s.LINE_20) == D("0.00")


def test_an_answer_of_2_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        s.sheet(tmp_path, "10000", spouse=1, partner_net_income="0", spouse_claimed=2)


def test_the_part_subtracts_reads_the_flag_checks_the_answer_and_multiplies() -> None:
    before = s.steps(name="core/subtract_not_below_zero", reference=None)
    (subtract,) = [step for step in before if step["consumes"].get("amount") == s.LINE_16]
    (flag,) = [
        step
        for step in s.steps(name="core/first_record_count")
        if step["consumes"] != {"records": s.PARTNER_CHECKED}
    ]
    (check,) = [
        step
        for step in s.steps(name="ca/yes_or_no_count")
        if step["consumes"] == {"count": s.LINE_20_INPUT}
    ]
    (conditions,) = s.steps(name="ca/count_by_conditions")
    (line,) = s.steps(reference="20")

    s.assert_step(
        subtract,
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"amount": s.LINE_16, "less": s.LINE_19},
        produces={"output": "ca-nt/nt479_supplement_before_conditions"},
    )
    assert "reference" not in subtract
    s.assert_step(
        flag,
        consumes={"records": "ca/t1_lines_copied_by_provinces.age_18_or_older"},
        blank={"records": {"ca/age_18_or_older": "pass_on"}},
        produces={"output": "ca-nt/nt479_age_18_or_older"},
    )
    s.assert_step(
        check,
        blank={"count": "0"},
        produces={"output": "ca-nt/nt479_spouse_claimed_supplement_checked"},
    )
    s.assert_step(
        conditions,
        params={"conditions": s.LINE_20_CONDITIONS},
        consumes={
            "counts": [
                "ca-nt/nt479_age_18_or_older",
                "ca-nt/nt479_spouse_claimed_supplement_checked",
            ],
            "amounts": [],
        },
        blank={"counts": "1"},
        produces={"output": "ca-nt/nt479_supplement_conditions_count_line_20"},
    )
    for helper in (subtract, flag, check, conditions):
        assert "reference" not in helper
    assert line == {
        "name": "core/times_count",
        "title": "Cost of living tax credit supplement",
        "reference": "20",
        "unit": "ca/cad",
        "params": {"rounding": s.CENT_ROUNDING},
        "consumes": {
            "amount": "ca-nt/nt479_supplement_before_conditions",
            "count": "ca-nt/nt479_supplement_conditions_count_line_20",
        },
        "produces": {"output": s.LINE_20},
    }
