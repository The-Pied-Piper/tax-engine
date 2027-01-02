"""Quebec Schedule K (TP-1.D.K-V, 2025-12), Part B section 1, end to end: the months checked decide
the months counted, not line 50.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "Did any of the
following apply in 2025? If so, check YES for each applicable situation and check the month(s) for
which the situation(s) applied to you (for at least one day). Do not check the same month more than
once."; line 50 "You were covered by basic prescription drug insurance provided by a group
insurance plan ... 50", line 52 "You received last-resort financial assistance or payments under
the Aim for Employment Program or the Basic Income Program ... 52"; "Number of months checked from
January to June 60 + from July to December 61 = Add boxes 60 and 61. 62". Part C: "If the amount on
line 48 ... is more than $14,669, enter $766 on line 84"; "is more than $5,000 but not more than
$14,669, complete only column B" (without a spouse: line 78 5,000.00, line 80 11.76%, line 82
392.00, "Add lines 81 and 82 (maximum $766)"); "Amount from line 84 x Number of months entered in
box 62 / 12 ... 85"; "Subtract line 85 from line 84. = 86"; "Maximum premium for 2025 ... 87
755.00";
"Number of months entered in box 60 x $62.00"; "Number of months entered in box 61 x $63.83";
"Add the results. = 88"; "Subtract line 88 from line 87. = 89"; "Enter the amount from line 86 or
line 89, whichever is less. ... 90"; line 98 is line 90 for a filer who does not pay a spouse's
premium.

Hand-computed (no spouse). Salary 70,000: line 36 is 67,915.00, line 46 19,890.00, line 48 =
48,025.00, more than $14,669 so line 84 = 766.00. Salary 28,000: line 36 is 26,335.00 (28,000 less
1,665.00 of deductions, as in the other Schedule K tests), line 48 = 26,335.00 - 19,890.00 =
6,445.00, column B: line 79 = 6,445.00 - 5,000.00 = 1,445.00, line 81 = 1,445.00 x 11.76% =
169.932, so 169.93, line 83 = 169.93 + 392.00 = 561.93 (under the 766 maximum), line 84 561.93.

Salary 70,000 (line 84 766.00):
- no month: line 85 0.00, 86 766.00, 88 0.00, 89 755.00, 90 = lesser = 755.00, line 98 755.00.
- January to June: box 60 6, box 61 0, box 62 6; line 85 = 766.00 x 6 / 12 = 383.00, 86 = 383.00,
  88 = 6 x 62.00 = 372.00, 89 = 755.00 - 372.00 = 383.00, line 90 = line 98 = 383.00.
- March and September: boxes 60 and 61 are 1 each, box 62 2; line 85 = 766.00 x 2 / 12 = 127.67
  (127.666...), 86 = 638.33, 88 = 62.00 + 63.83 = 125.83, 89 = 629.17, line 98 = 629.17.
- all twelve months: box 62 12, line 85 766.00, 86 0.00, line 98 0.00.
- line 59 yes alone (no month checked): guide TP-1.G-V (2025-12), "Other situations (lines 59 and 73
  of Schedule K)": "Enter '12' on line 62 or 76 of Schedule K", so box 62 = 12 with boxes 60 and 61
  at 0; line 85 = 766.00 x 12 / 12 = 766.00, 86 = 0.00, 90 = 0.00, line 98 0.00.
Salary 28,000 (line 84 561.93):
- no month: 85 0.00, 86 561.93, 88 0.00, 89 755.00, line 98 561.93.
- January to June: line 85 = 561.93 x 6 / 12 = 280.965, so 280.97 (half up), 86 = 280.96, 88 372.00,
  89 = 383.00, line 98 = 280.96.
- all twelve months: 85 561.93, 86 0.00, line 98 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS

D = Decimal
FIRST_HALF = MONTHS[:6]
LINE_50 = "ca-qc/schedule_k_group_plan_covered_line_50"
LINE_52 = "ca-qc/schedule_k_last_resort_assistance_line_52"
LINE_59 = "ca-qc/schedule_k_other_situations_line_59"
BOXES = {
    "60": "ca-qc/schedule_k_months_january_to_june_box_60",
    "61": "ca-qc/schedule_k_months_july_to_december_box_61",
    "62": "ca-qc/schedule_k_months_total_box_62",
    "98": "ca-qc/schedule_k_premium_payable_line_98",
}


def schedule_k(salary: str, situations: tuple[str, ...], months: tuple[str, ...]) -> Worksheet:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    given += [Artifact(kinds.kind(name), 1) for name in situations]
    given += [Artifact(kinds.kind(f"ca-qc/schedule_k_month_{month}"), 1) for month in months]
    request = TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    (sheet,) = build_tax_computation().compute(request)["ca-qc/tp1_schedule_k"]
    return sheet


def figure(sheet: Worksheet, box: str) -> Decimal:
    value: Decimal = sheet.get(artifact_kinds().kind(BOXES[box])).value
    return value


@pytest.mark.parametrize(
    ("salary", "months", "boxes", "premium"),
    [
        ("70000", (), ("0", "0", "0"), "755.00"),
        ("70000", FIRST_HALF, ("6", "0", "6"), "383.00"),
        ("70000", ("march", "september"), ("1", "1", "2"), "629.17"),
        ("70000", MONTHS, ("6", "6", "12"), "0.00"),
        ("28000", (), ("0", "0", "0"), "561.93"),
        ("28000", FIRST_HALF, ("6", "0", "6"), "280.96"),
        ("28000", MONTHS, ("6", "6", "12"), "0.00"),
    ],
    ids=[
        "70000 no month", "70000 January to June", "70000 March and September",
        "70000 all twelve", "28000 no month", "28000 January to June", "28000 all twelve",
    ],
)  # fmt: skip
def test_the_premium_follows_the_months_checked_under_a_group_plan(
    salary: str, months: tuple[str, ...], boxes: tuple[str, str, str], premium: str
) -> None:
    # With no month checked nothing is answered: a yes with no month is refused.
    sheet = schedule_k(salary, (LINE_50,) if months else (), months)

    assert tuple(figure(sheet, box) for box in ("60", "61", "62")) == tuple(D(b) for b in boxes)
    assert figure(sheet, "98") == D(premium)


def test_line_59_alone_enters_12_months_and_no_premium_is_payable() -> None:
    sheet = schedule_k("70000", (LINE_59,), ())

    assert tuple(figure(sheet, box) for box in ("60", "61", "62")) == (D("0"), D("0"), D("12"))
    assert figure(sheet, "98") == D("0.00")


def test_two_situations_sharing_the_same_months_count_each_month_once() -> None:
    sheet = schedule_k("70000", (LINE_50, LINE_52), FIRST_HALF)

    assert figure(sheet, "62") == D("6")
    assert figure(sheet, "98") == D("383.00")


@pytest.mark.parametrize(
    "answer", ["ca-qc/solidarity_children", "ca-qc/solidarity_shared_custody_children"]
)
def test_one_family_allowance_child_raises_the_income_where_the_premium_starts(
    answer: str,
) -> None:
    sheet = schedule_k("40000", (answer,), ())

    assert figure(sheet, "98") == D("506.66")
