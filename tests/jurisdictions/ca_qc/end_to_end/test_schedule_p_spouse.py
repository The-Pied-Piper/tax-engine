"""Quebec Schedule P (TP-1.D.P-V, 2025-12) for a filer with a spouse on December 31, end to end.

Quebec, 2025, the real manifest. Form text: Part A line 49 "Work income", column "Your spouse on
December 31, 2025"; Part C "53: Amount from line 275 of your spouse's return (spouse on December
31, 2025)", "54: Add lines 52 and 53. Family income"; Part E, section 1 "Individual with a spouse
on December 31, 2025": "64: Add lines 29 and 49", "66: 19,534", "68: Amount from line 64 or line
66, whichever is less", "70: 3,600", "72: Subtract line 70 from line 68. If the result is
negative, enter 0", "74: If you designated a child on line 50, enter 25%. Otherwise, enter 11.6%",
"76: Multiply line 72 by line 74", "78: Amount from line 54", "80: 19,534", "82: Subtract line 80
from line 78. If the result is negative, enter 0", "83: Multiply line 82 by 10%", "84: Subtract
line 83 from line 76", "86: Amount on line 89 of your spouse's Schedule P", "87: Subtract line 86
from line 85"; Part F "89: Amount from line 87".

The spouse's lines 30 to 42 are optional inputs (figures of the spouse's return) and the partner's
net income the answer Schedule 5 takes on line 4: one question, one answer.

Hand-computed at a salary of $20,000, whose work income (line 29) is 20,000.00 and whose net
income (line 52) is 18,635.00. Partner of 0: line 64 is 20,000.00, line 68 is 19,534.00, line 72
is 15,934.00 and line 76 is 11.6% of it, 1,848.34; line 54 is 18,635.00, under the 19,534.00 of
line 80, so line 84 is 1,848.34 (a designated child: 25%, 3,983.50). Partner work income and net
income of 10,000: line 64 is 30,000.00, line 68, 72 and 76 as before; line 54 is 28,635.00, line
82 is 9,101.00, line 83 is 910.10 and line 84 is 938.24. A line 86 of 300.00 leaves 1,548.34 on
line 87. Without a spouse the partner's figures count for nothing and Part E, section 2 gives the
single filer's 584.02."""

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

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_30 = "ca-qc/schedule_p_spouse_line_30"
LINE_33 = "ca-qc/schedule_p_spouse_line_33"
LINE_42 = "ca-qc/schedule_p_spouse_line_42"
NET_INCOME = "ca/spouse_net_income_line_4"
CHILD = "ca-qc/schedule_p_designated_child_line_50"
LINE_86 = "ca-qc/schedule_p_spouse_line_89_line_86"
LINES = {
    "38": "ca-qc/schedule_p_spouse_line_38",
    "49": "ca-qc/schedule_p_spouse_work_income_line_49",
    "53": "ca-qc/schedule_p_spouse_net_income_line_53",
    "54": "ca-qc/schedule_p_family_income_line_54",
    "64": "ca-qc/schedule_p_with_spouse_line_64",
    "68": "ca-qc/schedule_p_with_spouse_income_line_68",
    "72": "ca-qc/schedule_p_with_spouse_income_over_exempt_line_72",
    "74": "ca-qc/schedule_p_with_spouse_rate_line_74",
    "76": "ca-qc/schedule_p_with_spouse_before_reduction_line_76",
    "82": "ca-qc/schedule_p_with_spouse_family_income_over_threshold_line_82",
    "83": "ca-qc/schedule_p_with_spouse_reduction_line_83",
    "84": "ca-qc/schedule_p_with_spouse_line_84",
    "87": "ca-qc/schedule_p_with_spouse_line_87",
    "89": "ca-qc/schedule_p_work_premium_line_89",
    "90": "ca-qc/schedule_p_tax_credits_line_90",
}


def schedule_p(**given: str | int) -> Worksheet:
    kinds = artifact_kinds()
    answers: dict[str, str] = {
        "spouse": SPOUSE,
        "line_30": LINE_30,
        "line_33": LINE_33,
        "line_42": LINE_42,
        "net": NET_INCOME,
        "line_275": "ca-qc/spouse_net_income_line_275",
        "child": CHILD,
        "line_86": LINE_86,
    }
    starting: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("20000"))]
    if given.get("spouse") == 1 and "net" not in given:
        given = {**given, "net": "0"}
    if given.get("spouse") == 1:
        given = {**given, "line_275": str(max(D(str(given["net"])), D(0)))}
    for name, value in given.items():
        kind = kinds.kind(answers[name])
        starting.append(Artifact(kind, value if isinstance(value, int) else D(value)))
    sheets = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2025, tuple(starting)))
    (sheet,) = sheets["ca-qc/schedule_p"]
    return sheet


def lines(sheet: Worksheet, *numbers: str) -> dict[str, Decimal]:
    kinds = artifact_kinds()
    return {number: sheet.get(kinds.kind(LINES[number])).value for number in numbers}


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        # A spouse with no income: section 1 prints the couple's figures.
        (
            {"spouse": 1},
            {
                "49": "0.00",
                "53": "0.00",
                "64": "20000.00",
                "68": "19534.00",
                "72": "15934.00",
                "74": "0.116",
                "76": "1848.34",
                "82": "0.00",
                "83": "0.00",
                "84": "1848.34",
                "87": "1848.34",
                "89": "1848.34",
                "90": "1848.34",
            },
        ),  # fmt: skip
        # A designated child on line 50 takes the 25% of line 74.
        (
            {"spouse": 1, "child": 1},
            {"74": "0.25", "76": "3983.50", "84": "3983.50", "90": "3983.50"},
        ),
        # The partner's work income raises line 64 (above line 66, so line 68 stays) and the
        # partner's net income raises the family income of line 54 over the threshold of line 80.
        (
            {"spouse": 1, "line_30": "10000", "net": "10000"},
            {
                "49": "10000.00",
                "53": "10000.00",
                "54": "28635.00",
                "64": "30000.00",
                "68": "19534.00",
                "76": "1848.34",
                "82": "9101.00",
                "83": "910.10",
                "84": "938.24",
                "89": "938.24",
                "90": "938.24",
            },
        ),  # fmt: skip
        # Lines 33 (research grants) and 42 (a deduction on line 293) are part of line 49 too:
        # 10,000 + 2,000 - 500 = 11,500.00, line 64 31,500.00; line 68 stays at 19,534.00.
        (
            {"spouse": 1, "line_30": "10000", "line_33": "2000", "line_42": "500"},
            {"38": "12000.00", "49": "11500.00", "64": "31500.00", "68": "19534.00"},
        ),
        # Line 86, the spouse's own claim, comes off line 85 (line 84).
        ({"spouse": 1, "line_86": "300"}, {"84": "1848.34", "87": "1548.34", "90": "1548.34"}),
        # The partner's figures count only with a spouse: section 2 gives the single 584.02.
        (
            {"spouse": 0, "line_30": "10000", "net": "10000"},
            {"49": "0.00", "53": "0.00", "54": "18635.00", "89": "584.02", "90": "584.02"},
        ),
    ],
)
def test_the_lines_of_a_filer_with_a_spouse(
    given: dict[str, str | int], expected: dict[str, str]
) -> None:
    assert lines(schedule_p(**given), *expected) == {k: D(v) for k, v in expected.items()}
