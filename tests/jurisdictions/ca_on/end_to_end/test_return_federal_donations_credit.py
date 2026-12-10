"""The federal donations and gifts credit (Schedule 9 lines 15 to 23, T1 line 34900) end to end.

Ontario, 2025, the real manifest. Schedule 9 (5000-S9): line 12 is the typed total; line 13 is the
lesser of line 12 and $200; line 14 is line 12 less line 13; line 16 is line 14 less line 15 (the
ecological gifts before 2016), not below 0; line 19 is the taxable income less 253,414.00, not below
0; line F is the lesser of lines 16 and 19; line 20 is line F x 33%; line 21 is (line 14 less line
F)
x 29%; line 22 is line 13 x 14.5%; line 23 adds them and T1 line 34900 is that amount.

Hand-computed. A $70,000 salary has a taxable income of 69,335.00, below the threshold, with line 12
of 1,000: line 13 200, line 14 800, line F 0, line 21 800 x 29% = 232.00, line 22 200 x 14.5% =
29.00,
so line 23 is 261.00. A $300,000 salary has a taxable income of 298,926.00, so line 19 is 45,512.00;
with line 12 of 100,000 and line 15 of 5,000, line 16 is 99,800 - 5,000 = 94,800, line F is 45,512,
line 20 is 45,512 x 33% = 15,018.96, line 21 is (99,800 - 45,512) x 29% = 54,288 x 29% = 15,743.52,
line 22 is 29.00 and line 23 is 30,791.48.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
SCHEDULE_9 = "ca/schedule_9_allowable_donations"
T1 = "ca/t1_tax_and_credits"


def _figures(salary: str, line_12: str | None, line_15: str | None = None) -> dict[str, Decimal]:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if line_12 is not None:
        given.append(Artifact(kinds.kind("ca/donations_and_gifts_line_12"), D(line_12)))
    if line_15 is not None:
        given.append(Artifact(kinds.kind("ca/ecological_gifts_before_2016"), D(line_15)))
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (schedule_9,) = sheets[SCHEDULE_9]
    (t1,) = sheets[T1]
    return {
        name: sheet.get(kinds.kind(f"ca/{name}")).value
        for sheet, name in [
            (schedule_9, "high_income_donation_credit"),
            (schedule_9, "regular_rate_donation_credit"),
            (schedule_9, "first_tier_donation_credit"),
            (schedule_9, "donations_and_gifts_credit"),
            (t1, "donations_and_gifts_line_34900"),
            (t1, "non_refundable_tax_credits"),
        ]
    }


@pytest.mark.parametrize(
    ("salary", "line_12", "line_15", "expected"),
    [
        ("70000", "1000", None, ("0.00", "232.00", "29.00", "261.00", "3446.54")),
        (
            "300000",
            "100000",
            "5000",
            ("15018.96", "15743.52", "29.00", "30791.48", "33755.65"),
        ),
    ],
)
def test_the_schedule_9_credit_lines_reach_t1_line_34900_and_line_35000(
    salary: str, line_12: str, line_15: str | None, expected: tuple[str, ...]
) -> None:
    figures = _figures(salary, line_12, line_15)

    assert figures["high_income_donation_credit"] == D(expected[0])
    assert figures["regular_rate_donation_credit"] == D(expected[1])
    assert figures["first_tier_donation_credit"] == D(expected[2])
    assert figures["donations_and_gifts_credit"] == D(expected[3])
    assert figures["donations_and_gifts_line_34900"] == D(expected[3])
    assert figures["non_refundable_tax_credits"] == D(expected[4])


def test_a_salary_only_caller_gets_no_donations_credit() -> None:
    figures = _figures("70000", None)

    assert figures["donations_and_gifts_line_34900"] == D("0.00")
    assert figures["non_refundable_tax_credits"] == D("3185.54")


def test_the_top_up_tax_credit_reaches_line_35000_when_line_33800_is_large() -> None:
    """Federal Worksheet 5000-D1 "Line 34990 - Top-up tax credit", hand-computed.

    A $70,000 salary with 100,000 of medical expenses and line 12 of 1,000: line 33800 is 17,383.93
    and Schedule 9 line 22 is 29.00, so worksheet line 3 is 17,412.93, line 5 is
    17,412.93 - 8,319.38 = 9,093.55 and line 7 is 9,093.55 x 3.45% = 313.73. Line 35000 is
    17,383.93 + 261.00 + 313.73.
    """
    kinds = artifact_kinds()
    given = (
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(kinds.kind("ca/medical_expenses"), D("100000")),
        Artifact(kinds.kind("ca/donations_and_gifts_line_12"), D("1000")),
    )
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, given)
    )
    (t1,) = sheets[T1]

    assert t1.get(kinds.kind("ca/top_up_tax_credit")).value == D("313.73")
    assert t1.get(kinds.kind("ca/non_refundable_tax_credits")).value == D("17958.66")


def test_the_top_up_tax_credit_is_zero_below_the_threshold() -> None:
    kinds = artifact_kinds()
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D("70000")),)
        )
    )
    (t1,) = sheets[T1]

    assert t1.get(kinds.kind("ca/top_up_tax_credit")).value == D("0.00")
