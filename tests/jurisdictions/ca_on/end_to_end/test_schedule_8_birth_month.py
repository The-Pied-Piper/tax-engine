"""Ontario 2025 and 2026 returns of a filer who turns 18 or 70 in the year: Schedule 8 by month.

Form text (CRA 5000-s8-25e.txt, Part 2 line A): "a) You turned 18 years of age in 2025. Enter the
number of months in the year after the month you turned 18 on line A" and "f) You turned 70 years of
age in 2025 and did not elect to stop paying CPP contributions. Enter the number of months in the
year, up to and including the month you turned 70 years of age, on line A". The "Monthly proration
for 2025" table then gives lines B to E for the months on line A, and Part 3 lines 1 to 28 follow.

Salary $70,000 (T4 box 26), no CPP typed, taken through the real Ontario take-home manifest, with
the year and month of birth as the T1 asks for them. Hand computed from the printed table, rounded
half up to the cent as the form's cent lines are:

Born January 1955 (turns 70 in January, so 1 month): line B $5,941.67, line D $6,766.67, line E
$291.67. Line 2 is the lesser of D and the $70,000 on line 1, $6,766.67; line 4 is 6,766.67 minus
5,941.67 = $825.00; line 5 is 6,766.67 minus 825.00 = $5,941.67; line 7 is 5,941.67 minus 291.67 =
$5,650.00. Line 11 is 5,650.00 x 4.95% = 279.675, $279.68; line 12 is 5,650.00 x 1% = $56.50; line
22 is 825.00 x 4% = $33.00; line 28 is 56.50 + 33.00 = $89.50.

Born July 2007 (turns 18 in July, so the 5 months August to December): line B $29,708.33, line D
$33,833.33, line E $1,458.33. Line 2 is $33,833.33; line 4 is 33,833.33 minus 29,708.33 = $4,125.00;
line 5 is 33,833.33 minus 4,125.00 = $29,708.33; line 7 is 29,708.33 minus 1,458.33 = $28,250.00.
Line 11 is 28,250.00 x 4.95% = 1,398.375, $1,398.38; line 12 is $282.50; line 22 is 4,125.00 x 4% =
$165.00; line 28 is 282.50 + 165.00 = $447.50.

A full year (no month given) is the printed 12-month row: line 25 $3,291.75, line 28 $665.00
(`test_schedule_8.py`).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.deductions import (
    CPP_ADDITIONAL_MAXIMUM_PENSIONABLE_EARNINGS,
    CPP_BASIC_EXEMPTION,
    CPP_MAXIMUM_PENSIONABLE_EARNINGS,
    CPP_MONTHS_LINE_A,
    CPP_PART_3_LINE_2,
    CPP_PART_3_LINE_4,
    CPP_PART_3_LINE_5,
    CPP_PART_3_LINE_7,
    CPP_PART_3_LINE_11,
    CPP_PART_3_LINE_12,
    CPP_PART_3_LINE_22,
    SCHEDULE_8_CPP_BASE_CONTRIBUTIONS_ON_RETURN,
    SCHEDULE_8_CPP_ENHANCED_CONTRIBUTIONS_ON_RETURN,
)
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_MONTH, BIRTH_YEAR

D = Decimal
LINES = {
    "B": CPP_MAXIMUM_PENSIONABLE_EARNINGS,
    "D": CPP_ADDITIONAL_MAXIMUM_PENSIONABLE_EARNINGS,
    "E": CPP_BASIC_EXEMPTION,
    "2": CPP_PART_3_LINE_2,
    "4": CPP_PART_3_LINE_4,
    "5": CPP_PART_3_LINE_5,
    "7": CPP_PART_3_LINE_7,
    "11": CPP_PART_3_LINE_11,
    "12": CPP_PART_3_LINE_12,
    "22": CPP_PART_3_LINE_22,
    "25": SCHEDULE_8_CPP_BASE_CONTRIBUTIONS_ON_RETURN,
    "28": SCHEDULE_8_CPP_ENHANCED_CONTRIBUTIONS_ON_RETURN,
}
ONE_MONTH_70K = {
    "B": "5941.67",
    "D": "6766.67",
    "E": "291.67",
    "2": "6766.67",
    "4": "825.00",
    "5": "5941.67",
    "7": "5650.00",
    "11": "279.68",
    "12": "56.50",
    "22": "33.00",
    "25": "279.68",
    "28": "89.50",
}
FIVE_MONTHS_70K = {
    "B": "29708.33",
    "D": "33833.33",
    "E": "1458.33",
    "2": "33833.33",
    "4": "4125.00",
    "5": "29708.33",
    "7": "28250.00",
    "11": "1398.38",
    "12": "282.50",
    "22": "165.00",
    "25": "1398.38",
    "28": "447.50",
}


def schedule_8(year: int, birth_year: int | None, birth_month: int | None) -> Worksheet:
    given: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    if birth_month is not None:
        given.append(Artifact(BIRTH_MONTH, birth_month))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), year, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_8"]
    return sheet


@pytest.mark.parametrize(
    ("birth_year", "birth_month", "months", "expected"),
    [
        (1955, 1, 1, ONE_MONTH_70K),
        (2007, 7, 5, FIVE_MONTHS_70K),
    ],
)
def test_a_filer_turning_70_or_18_pays_cpp_only_for_the_months_from_the_month_of_birth(
    birth_year: int, birth_month: int, months: int, expected: dict[str, str]
) -> None:
    sheet = schedule_8(2025, birth_year, birth_month)

    assert sheet.get(CPP_MONTHS_LINE_A).value == months
    assert {line: sheet.get(kind).value for line, kind in LINES.items()} == {
        line: D(value) for line, value in expected.items()
    }


@pytest.mark.parametrize("birth_year", [1955, 2007])
def test_without_a_month_of_birth_the_filer_pays_cpp_for_the_full_year(birth_year: int) -> None:
    sheet = schedule_8(2025, birth_year, None)

    assert sheet.get(CPP_MONTHS_LINE_A).value == 12
    assert sheet.get(SCHEDULE_8_CPP_BASE_CONTRIBUTIONS_ON_RETURN).value == D("3291.75")
    assert sheet.get(SCHEDULE_8_CPP_ENHANCED_CONTRIBUTIONS_ON_RETURN).value == D("665.00")
