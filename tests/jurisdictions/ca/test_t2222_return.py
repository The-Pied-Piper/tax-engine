"""Form T2222 (2025) across its lines and into the T1, for a single filer in Zone A.

The ticket's table: 365 days and 365 additional days, no travel, no special work site. CPP enhanced
contributions are 1% of (salary less 3,500), net income (T1 line 23600) is the salary less them,
line 12 is 20% of net income, line 13 is the lesser of 8,030.00 (line 11) and line 12, and T1 line
26000 is net income less line 25500 (line 19). The 20% cap meets line 11 at net income 40,150.
Every figure is hand-computed. The line modules own each line's wiring; this one owns the figures
that cross lines. The form is composed by `tests/t2222_support.py` (no province imports it yet).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import amount, days, figure, t1, t1_income, t2222, worksheets

D = Decimal

# salary: (net income 23600, line 12, line 13 = line 19 = T1 25500, taxable income 26000).
TABLE = [
    ("20000", "19835.00", "3967.00", "3967.00", "15868.00"),
    ("30000", "29735.00", "5947.00", "5947.00", "23788.00"),
    ("70000", "69335.00", "13867.00", "8030.00", "61305.00"),
    ("200000", "198926.00", "39785.20", "8030.00", "190896.00"),
]


@pytest.mark.parametrize(("salary", "net_income", "line_12", "line_13", "taxable_income"), TABLE)
def test_the_table_from_the_salary_to_line_26000(
    tmp_path: Path, salary: str, net_income: str, line_12: str, line_13: str, taxable_income: str
) -> None:
    sheets = worksheets(tmp_path, salary, *days(365, 365))
    form = t2222(sheets)

    assert figure(form, "ca/t2222_line_3") == figure(form, "ca/t2222_line_5") == D("8030.00")
    assert figure(t1_income(sheets), "ca/net_income") == D(net_income)
    assert figure(form, "ca/t2222_line_12") == D(line_12)
    assert figure(form, "ca/t2222_line_13") == D(line_13)
    assert figure(form, "ca/t2222_line_19") == D(line_13)
    assert figure(t1(sheets), "ca/t1_line_25500") == D(line_13)
    assert figure(t1(sheets), "ca/taxable_income") == D(taxable_income)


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


def test_travel_deduction_is_added_to_the_residency_deduction_on_line_19(tmp_path: Path) -> None:
    # Salary 70,000: line 17 is 8,030.00; line 14 is 1,200.00 and line 15 is 50% of a box B total of
    # 1,200.00, so line 16 is 1,800.00 and line 19 is 9,830.00; line 26000 is 69,335.00 less it.
    given = (amount("ca/t2222_line_14", "1200"), amount("ca/t2222_box_b_total", "1200"))
    sheets = worksheets(tmp_path, "70000", *days(365, 365), *given)

    assert figure(t2222(sheets), "ca/t2222_line_19") == D("9830.00")
    assert figure(t1(sheets), "ca/taxable_income") == D("59505.00")


@pytest.mark.parametrize(("salary", "deduction"), [("20000", "3967.00"), ("70000", "8030.00")])
def test_a_t2222_with_no_days_deducts_a_full_year(
    tmp_path: Path, salary: str, deduction: str
) -> None:
    # Both lines of days are blank, read as 365: line 11 is 8,030.00, held to 20% of net income at
    # 20,000 (3,967.00) and not at 70,000, so line 19 is that and line 26000 is net income less it.
    sheets = worksheets(tmp_path, salary)

    assert figure(t1(sheets), "ca/t1_line_25500") == D(deduction)
    assert figure(t1(sheets), "ca/taxable_income") == figure(
        t1_income(sheets), "ca/net_income"
    ) - D(deduction)
