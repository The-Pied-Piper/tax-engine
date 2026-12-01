"""Form T2222 (2025) Zone A, one test per printed line, through the engine.

Form text (CRA T2222, Northern Residents Deductions, 2025): "Line 1: Enter the number of days you
lived in a prescribed northern zone in 2025 multiplied by $11.00. ... Line 2: Enter the number of
days you qualify for the additional residency amount in 2025 multiplied by $11.00. Line 3 ...: Line
1 plus line 2. Line 4 ...: If you worked at a special work site, enter the amount from box 31 of
your T4 slip ... Line 5: Line 3 minus line 4 (if negative, enter "0"). ... Line 11: Line 5 plus
line 10. Line 12: Enter your net income from line 23600 of your return multiplied by 20%. Line 13:
Enter whichever is less: amount from line 11 or line 12. ... Line 16: Line 14 plus line 15. Line
17: Enter the amount from line 13 in Step 2. Line 18: Enter the amount from line 16 in Step 3. Line
19: Line 17 plus line 18."

Zone B (lines 6 to 10) is not built, so line 11 is line 5 and line 13 reads line 5. Lines 11, 17
and 18 are read where they are used and have no figure of their own: their tests check the lines
that read them. The form is composed by `tests/t2222_support.py` (no province imports it yet) with
the T1 forms and Schedule 8, which give the net income of line 23600. Every salary figure is
hand-computed: CPP enhanced contributions are 1% of (salary less 3,500), net income is the salary
less them, and line 12 is 20% of net income.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine.domain.artifact import Artifact
from tests.t2222_support import amount, days, figure, t1, t2222, worksheets

D = Decimal

# salary: (net income, line 12, line 13).
TABLE = [
    ("20000", "19835.00", "3967.00", "3967.00"),
    ("30000", "29735.00", "5947.00", "5947.00"),
    ("70000", "69335.00", "13867.00", "8030.00"),
    ("200000", "198926.00", "39785.20", "8030.00"),
]


def line(tmp_path: Path, name: str, salary: str = "70000", *given_more: Artifact[Any]) -> Decimal:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365), *given_more))
    return figure(sheet, f"ca/t2222_{name}")


@pytest.mark.parametrize(("typed", "expected"), [(365, "4015.00"), (200, "2200.00"), (0, "0.00")])
def test_line_1_is_the_days_times_11_dollars(tmp_path: Path, typed: int, expected: str) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(typed)))

    assert figure(sheet, "ca/t2222_line_1") == D(expected)


def test_line_1_and_line_2_are_blank_days_read_as_0(tmp_path: Path) -> None:
    sheet = t2222(worksheets(tmp_path, "70000"))

    assert figure(sheet, "ca/t2222_line_1") == D("0.00")
    assert figure(sheet, "ca/t2222_line_2") == D("0.00")
    assert figure(sheet, "ca/t2222_line_13") == D("0.00")


@pytest.mark.parametrize(("typed", "expected"), [(365, "4015.00"), (100, "1100.00"), (0, "0.00")])
def test_line_2_is_the_additional_days_times_11_dollars(
    tmp_path: Path, typed: int, expected: str
) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(0, typed)))

    assert figure(sheet, "ca/t2222_line_2") == D(expected)


@pytest.mark.parametrize(
    ("line_1", "line_2", "expected"),
    [(365, 365, "8030.00"), (200, 100, "3300.00"), (365, 0, "4015.00")],
)
def test_line_3_is_line_1_plus_line_2(
    tmp_path: Path, line_1: int, line_2: int, expected: str
) -> None:
    sheet = t2222(worksheets(tmp_path, "70000", *days(line_1, line_2)))

    assert figure(sheet, "ca/t2222_line_3") == D(expected)


def test_line_4_typed_in_is_taken_off_line_3_on_line_5(tmp_path: Path) -> None:
    # 8,030.00 less 1,500.50 of box 31 benefits, at salary 70,000 where the 20% cap does not bind.
    given = amount("ca/t2222_line_4", "1500.50")

    assert line(tmp_path, "line_5", "70000", given) == D("6529.50")
    assert line(tmp_path, "line_13", "70000", given) == D("6529.50")


def test_line_4_typed_in_lowers_the_t1_taxable_income_deduction(tmp_path: Path) -> None:
    # Net income 69,335.00; line 19 is line 13, which is line 5 (6,530.00); line 26000 is
    # 69,335.00 less 6,530.00.
    sheets = worksheets(tmp_path, "70000", *days(365, 365), amount("ca/t2222_line_4", "1500"))

    assert figure(t2222(sheets), "ca/t2222_line_19") == D("6530.00")
    assert figure(t1(sheets), "ca/taxable_income") == D("62805.00")


@pytest.mark.parametrize(
    ("line_4", "expected"),
    [(None, "8030.00"), ("1500", "6530.00"), ("8030", "0.00"), ("9000", "0.00")],
)
def test_line_5_is_line_3_less_line_4_and_never_below_zero(
    tmp_path: Path, line_4: str | None, expected: str
) -> None:
    given = () if line_4 is None else (amount("ca/t2222_line_4", line_4),)

    assert line(tmp_path, "line_5", "70000", *given) == D(expected)


def test_line_11_is_line_5_so_line_13_reads_line_5(tmp_path: Path) -> None:
    # At salary 70,000 the cap does not bind (line 12 is 13,867.00): line 13 is line 5 as it is.
    assert line(tmp_path, "line_13") == line(tmp_path, "line_5") == D("8030.00")


@pytest.mark.parametrize(("salary", "net_income", "line_12", "line_13"), TABLE)
def test_line_12_is_20_percent_of_the_t1_net_income(
    tmp_path: Path, salary: str, net_income: str, line_12: str, line_13: str
) -> None:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_net_income_line_23600") == D(net_income)
    assert figure(sheet, "ca/t2222_line_12") == D(line_12)


@pytest.mark.parametrize(("salary", "net_income", "line_12", "line_13"), TABLE)
def test_line_13_is_the_lesser_of_line_11_and_line_12(
    tmp_path: Path, salary: str, net_income: str, line_12: str, line_13: str
) -> None:
    # The 20% cap binds at 20,000 and 30,000; line 11 (8,030.00) binds at 70,000 and 200,000.
    assert line(tmp_path, "line_13", salary) == D(line_13)


@pytest.mark.parametrize(
    ("salary", "line_12", "line_13"),
    [
        # Net income 40,149.00: 20% is 8,029.80, one dollar under the cap's meeting point.
        ("40519.19", "8029.80", "8029.80"),
        # Net income 40,150.00: 20% is exactly 8,030.00, equal to line 11.
        ("40520.20", "8030.00", "8030.00"),
        # Net income 40,151.00: 20% is 8,030.20, so line 11 (8,030.00) is the lesser.
        ("40521.21", "8030.20", "8030.00"),
    ],
)
def test_the_cap_meets_line_11_at_net_income_40150(
    tmp_path: Path, salary: str, line_12: str, line_13: str
) -> None:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_line_12") == D(line_12)
    assert figure(sheet, "ca/t2222_line_13") == D(line_13)


@pytest.mark.parametrize(
    ("line_14", "line_15", "expected"),
    [
        (None, None, "0.00"),
        ("1200", None, "1200.00"),
        (None, "600.50", "600.50"),
        ("1200", "600.50", "1800.50"),
    ],
)
def test_line_16_is_line_14_plus_line_15_each_blank_read_as_0(
    tmp_path: Path, line_14: str | None, line_15: str | None, expected: str
) -> None:
    given = [
        amount(name, text)
        for name, text in (("ca/t2222_line_14", line_14), ("ca/t2222_line_15", line_15))
        if text is not None
    ]

    assert line(tmp_path, "line_16", "70000", *given) == D(expected)


@pytest.mark.parametrize(("salary", "net_income", "line_12", "line_13"), TABLE)
def test_line_17_is_line_13_and_line_19_enters_it_on_line_25500(
    tmp_path: Path, salary: str, net_income: str, line_12: str, line_13: str
) -> None:
    # Line 18 is blank (no travel), so line 19 (17 plus 18) is line 13 alone.
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_line_19") == D(line_13)


def test_line_18_is_line_16_added_to_line_17_on_line_19(tmp_path: Path) -> None:
    # Line 17 is 8,030.00 (salary 70,000); line 18 is line 16, 1,200.00 plus 600.00.
    given = (amount("ca/t2222_line_14", "1200"), amount("ca/t2222_line_15", "600"))

    assert line(tmp_path, "line_16", "70000", *given) == D("1800.00")
    assert line(tmp_path, "line_19", "70000", *given) == D("9830.00")
