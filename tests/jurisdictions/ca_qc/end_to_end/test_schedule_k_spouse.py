"""Quebec Schedule K (TP-1.D.K-V, 2025-12) for a filer with a spouse on December 31, end to end:
the worked returns A to D of the ticket over the real manifest, and returns E and F, in which the
filer chooses to pay the spouse's premium (lines 91 to 97).

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, confirmed 2026-12-15 on the ticket):
Part A: "Amount from line 275 of your return ... 36"; "Amount from line 275 of your spouse's return
(spouse on December 31, 2025) + 37"; "Add lines 36 and 37. = 40"; "If you had a spouse on December
31, 2025, enter $32,240; otherwise, enter $19,890. 41"; "If you had a spouse on December 31, 2025,
and you had a dependent child (see line 447 in the guide for the definition), enter $4,220. If you
had more than one dependent child, enter $8,120. + 42"; "If you did not have a spouse on December
31, 2025, but you had a dependent child ... enter $12,350. If you had more than one dependent
child, enter $16,570. + 44"; "Add line 41 and, as applicable, line 42 or line 44. = 46"; "Subtract
line 46 from line 40. If the result is negative, enter 0. ... = 48". Part C, table "Individual with
a spouse on December 31": line 78 "0,000 00 | 5,000 00", line 80 "3.93% | 5.89%", line 82 "000 00 |
196 50"; "Add lines 81 and 82 (maximum $766). = 83".

Hand-computed at 2025, no group plan and no month checked (lines 85 and 88 are 0.00, so line 98 is
line 83 while it is under 755.00). At a salary of $30,000 line 36 is 28,315.00 and at $20,000 it is
18,635.00. Line 46 is line 41, 32,240.00, with no dependent child.

- Return A, $30,000, partner net income 0: line 37 0.00, line 40 28,315.00, line 48 0.00 (below
  32,240.00), column A: line 78 0.00, 79 0.00, 80 3.93%, 81 0.00, 82 0.00, 83 0.00, line 98 0.00.
- Return B, $30,000, partner net income 5,000: line 40 33,315.00, line 48 1,075.00, column A: line
  79 1,075.00, 81 = 1,075.00 x 3.93% = 42.2475, so 42.25, line 83 42.25, line 98 42.25.
- Return C, $20,000, partner net income 25,000: line 40 43,635.00, line 48 11,395.00, column B: line
  78 5,000.00, 79 6,395.00, 80 5.89%, 81 = 6,395.00 x 5.89% = 376.6655, so 376.67, 82 196.50, line
  83 573.17, line 98 573.17.
- Return D, $30,000, partner net income 0, one dependent child: line 41 32,240.00, line 42 4,220.00,
  line 44 0.00 (a spouse), line 46 36,460.00, line 48 0.00, line 98 0.00.
- Without a spouse (the answer 0, the partner's net income counting for nothing) the same salaries
  give the single filer's figures: $30,000 line 37 0.00, 40 28,315.00, 41 19,890.00, 46 19,890.00,
  line 48 8,425.00, column B 11.76%, 392.00, line 83 766.00, line 98 755.00 (the printed maximum);
  $20,000 line 48 0.00, line 98 0.00.

Spouse's premium (Part C lines 91 to 97; the printed constants are 755.00 on line 94, $62.00 on
the box 74 row, $63.83 on the box 75 row and 12 on line 92): "If you wish to pay your spouse's
premium, complete lines 91 through 97"; "Amount from line 84 ... 91"; "Amount from line 91 x
Number of months entered in box 76 / 12 ... 92"; "Subtract line 92 from line 91. = 93"; "Maximum
premium for 2025 ... 94 755 00"; "Number of months entered in box 74 x $62.00"; "Number of months
entered in box 75 x $63.83"; "Add the results. = 95"; "Subtract line 95 from line 94. = 96"; "Enter
the amount from line 93 or line 96, whichever is less. + 97"; "Add lines 90 and 97. ... = 98".
Line 91 is a copy of line 83. Line 92 is line 91 times box 76 over 12,
line 93 is line 91 less line 92, line 95 is box 74 x 62.00 plus box 75 x 63.83, line 96 is 755.00
less line 95, line 97 is the lesser of lines 93 and 96, line 98 is line 90 plus line 97.

- Return E, return B (line 83 42.25, line 90 42.25) and the choice to pay, no group plan for the
  spouse (box 76 0.00): line 92 = 42.25 x 0 / 12 = 0.00, line 93 42.25, line 95 0.00, line 96
  755.00, line 97 = the lesser of 42.25 and 755.00 = 42.25, line 98 = 42.25 + 42.25 = 84.50.
- Return F, return B, the choice to pay and the spouse's group plan checked (line 64 yes and every
  month checked: boxes 74 and 75 are 6.00 each, box 76 12.00): line 92 = 42.25 x 12 / 12 = 42.25,
  line 93 0.00, line 95 =
  6 x 62.00 + 6 x 63.83 = 372.00 + 382.98 = 754.98, line 96 = 755.00 - 754.98 = 0.02, line 97 = the
  lesser of 0.00 and 0.02 = 0.00, line 98 = 42.25 + 0.00 = 42.25.
- Not choosing to pay (the answer left out) leaves returns A to D as above: line 98 is line 90.

Return E, take-home and rates: deductions 3,601.36 of return A plus the premium 84.50 are 3,685.86,
take-home 30,000 - 3,685.86 = 26,314.14, average rate 3,685.86 / 30,000 = 0.122862, so 0.1229. The
marginal rate adds the premium row twice (line 90 and line 97 both grow with line 83, line 93 being
the lesser): 0.22064 + 2 x 3.93% x 0.99 = 0.22064 + 0.077814 = 0.298454, so 0.2985. That marginal
figure is derived like return B's and is to be confirmed on the first run.

The take-home and the rates (the premium is a tax line, TP-1 line 447, so it changes both). The
other figures are the engine's, which this ticket does not change: at $30,000 with a spouse the
income tax after the abatement is 1,364.16 before the premium and the contributions are 1,431.00 +
265.00 + 393.00 + 148.20 = 2,237.20; at $20,000 they are 128.01 and 891.00 + 165.00 + 262.00 + 98.80
= 1,416.80. Deductions A: 1,364.16 + 2,237.20 = 3,601.36, take-home 26,398.64, average rate 3,601.36
/ 30,000 = 0.12005, so 0.1200. B: the premium 42.25 makes it 3,643.61, take-home 26,356.39, 0.12145,
so 0.1215. C: the federal medical claim (5005-R line 111) counts the own premium and the spouse's
payable, 573.17 + 573.17 = 1,146.34, less line 113 595.05 is 551.29, at 14.5% 79.94, and 66.75 after
the 16.5% abatement, so the income tax is 128.01 - 66.75 = 61.26; 61.26 + 573.17 + 1,416.80 =
2,051.23, take-home 17,948.77, 0.102562, so 0.1026. The
marginal rate adds the premium row (the line 80 rate times the 0.99 of a salary dollar left in the
taxable income at $30,000, 0.93 at $20,000) to the rest, which the engine gives as 0.22064 at
$30,000 (Quebec 14% x 0.99 = 0.1386 and contributions 0.08204; no federal tax with a spouse) and
0.323382 at $20,000 (federal 0.111142, Quebec 14% x 0.93 = 0.1302, contributions 0.08204). A: no
premium income, 0.22064, so 0.2206. B: 0.22064 + 3.93% x 0.99 = 0.22064 + 0.038907 = 0.259547, so
0.2595. C: 0.323382 + 5.89% x 0.93 = 0.323382 + 0.054777 = 0.378159, so 0.3782.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_qc.catalog import (
    SCHEDULE_K_DEPENDENT_CHILDREN_LINE_44,
    TP1_DRUG_INSURANCE_PREMIUM_LINE_447,
)
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER = "ca/spouse_net_income_line_4"
LINE_275 = "ca-qc/spouse_net_income_line_275"
PAYS = "ca-qc/schedule_k_pays_spouse_premium"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
LINES = {
    "36": "ca-qc/schedule_k_net_income_line_36",
    "37": "ca-qc/schedule_k_spouse_net_income_line_37",
    "40": "ca-qc/schedule_k_total_line_40",
    "41": "ca-qc/schedule_k_amount_line_41",
    "42": "ca-qc/schedule_k_amount_line_42",
    "44": "ca-qc/schedule_k_amount_line_44",
    "46": "ca-qc/schedule_k_total_line_46",
    "76": "ca-qc/schedule_k_spouse_months_total_box_76",
    "48": "ca-qc/schedule_k_premium_income_line_48",
    "78": "ca-qc/schedule_k_column_lower_bound_line_78",
    "79": "ca-qc/schedule_k_income_over_lower_bound_line_79",
    "80": "ca-qc/schedule_k_column_rate_line_80",
    "81": "ca-qc/schedule_k_premium_on_excess_line_81",
    "82": "ca-qc/schedule_k_column_constant_line_82",
    "83": "ca-qc/schedule_k_column_premium_line_83",
    "90": "ca-qc/schedule_k_premium_line_90",
    "92": "ca-qc/schedule_k_spouse_premium_for_months_line_92",
    "93": "ca-qc/schedule_k_spouse_premium_after_months_line_93",
    "95": "ca-qc/schedule_k_spouse_months_premium_line_95",
    "96": "ca-qc/schedule_k_spouse_premium_remaining_line_96",
    "97": "ca-qc/schedule_k_spouse_premium_line_97",
    "98": "ca-qc/schedule_k_premium_payable_line_98",
}


def _given(
    salary: str,
    spouse: int | None,
    partner: str,
    children: int | None,
    pays: int | None = None,
    line_64: int | None = None,
) -> tuple[Any, ...]:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if spouse is not None:
        given.append(Artifact(kinds.kind(SPOUSE), spouse))
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
        given.append(Artifact(kinds.kind(LINE_275), D(partner)))
    if children is not None:
        given.append(Artifact(SCHEDULE_K_DEPENDENT_CHILDREN_LINE_44, children))
    if pays is not None:
        given.append(Artifact(kinds.kind(PAYS), pays))
    if line_64 is not None:
        given.append(Artifact(kinds.kind(LINE_64), line_64))
        # Covered, and every month checked: the months, not line 64, decide the months counted.
        given.extend(
            Artifact(kinds.kind(f"ca-qc/schedule_k_spouse_month_{m}"), line_64) for m in MONTHS
        )
    return tuple(given)


def schedule_k(
    salary: str,
    spouse: int | None,
    partner: str = "0",
    children: int | None = None,
    pays: int | None = None,
    line_64: int | None = None,
) -> Worksheet:
    request = TaxCalculationRequest(
        QUEBEC, 2025, _given(salary, spouse, partner, children, pays, line_64)
    )
    (sheet,) = build_tax_computation().compute(request)["ca-qc/tp1_schedule_k"]
    return sheet


def figures(sheet: Worksheet, *numbers: str) -> dict[str, Decimal]:
    kinds = artifact_kinds()
    return {number: sheet.get(kinds.kind(LINES[number])).value for number in numbers}


CASE_A = {
    "36": "28315.00", "37": "0.00", "40": "28315.00", "41": "32240.00", "42": "0.00",
    "44": "0.00", "46": "32240.00", "48": "0.00", "78": "0.00", "79": "0.00", "80": "0.0393",
    "81": "0.00", "82": "0.00", "83": "0.00", "98": "0.00",
}  # fmt: skip
CASE_B = CASE_A | {
    "37": "5000.00", "40": "33315.00", "48": "1075.00", "79": "1075.00", "81": "42.25",
    "83": "42.25", "98": "42.25",
}  # fmt: skip
CASE_C = {
    "36": "18635.00", "37": "25000.00", "40": "43635.00", "41": "32240.00", "42": "0.00",
    "44": "0.00", "46": "32240.00", "48": "11395.00", "78": "5000.00", "79": "6395.00",
    "80": "0.0589", "81": "376.67", "82": "196.50", "83": "573.17", "98": "573.17",
}  # fmt: skip
CASE_D = CASE_A | {"42": "4220.00", "46": "36460.00"}
CASE_E = CASE_B | {
    "76": "0.00", "90": "42.25", "92": "0.00", "93": "42.25", "95": "0.00", "96": "755.00",
    "97": "42.25", "98": "84.50",
}  # fmt: skip
CASE_F = CASE_B | {
    "76": "12.00", "90": "42.25", "92": "42.25", "93": "0.00", "95": "754.98", "96": "0.02",
    "97": "0.00", "98": "42.25",
}  # fmt: skip
SINGLE_30000 = {
    "36": "28315.00", "37": "0.00", "40": "28315.00", "41": "19890.00", "42": "0.00",
    "44": "0.00", "46": "19890.00", "48": "8425.00", "78": "5000.00", "79": "3425.00",
    "80": "0.1176", "81": "402.78", "82": "392.00", "83": "766.00", "98": "755.00",
}  # fmt: skip
SINGLE_20000 = {
    "36": "18635.00", "37": "0.00", "40": "18635.00", "41": "19890.00", "46": "19890.00",
    "48": "0.00", "98": "0.00",
}  # fmt: skip


@pytest.mark.parametrize(
    ("salary", "spouse", "partner", "children", "expected"),
    [
        ("30000", 1, "0", None, CASE_A),
        ("30000", 1, "5000", None, CASE_B),
        ("20000", 1, "25000", None, CASE_C),
        ("30000", 1, "0", 1, CASE_D),
        ("30000", 0, "5000", None, SINGLE_30000),
        ("20000", 0, "25000", None, SINGLE_20000),
    ],
    ids=["A", "B", "C", "D", "B without a spouse", "C without a spouse"],
)
def test_the_lines_of_returns_a_to_d_and_of_the_same_returns_without_a_spouse(
    salary: str, spouse: int, partner: str, children: int | None, expected: dict[str, str]
) -> None:
    sheet = schedule_k(salary, spouse, partner, children)

    assert figures(sheet, *expected) == {line: D(value) for line, value in expected.items()}


@pytest.mark.parametrize(
    ("line_64", "expected"),
    [(None, CASE_E), (1, CASE_F)],
    ids=["E: spouse pays, no group plan", "F: spouse pays, spouse's group plan"],
)
def test_the_lines_of_returns_e_and_f_in_which_the_spouse_premium_is_paid(
    line_64: int | None, expected: dict[str, str]
) -> None:
    sheet = schedule_k("30000", 1, "5000", None, pays=1, line_64=line_64)

    assert figures(sheet, *expected) == {line: D(value) for line, value in expected.items()}


def test_the_lines_of_return_b_with_the_spouse_covered_from_july_to_december() -> None:
    """Return B with the choice to pay and the spouse's group plan checked for July to December:
    box 75 is 6.00, box 76 is 6.00 (box 74 0.00), line 92 = 42.25 x 6 / 12 = 21.125 = 21.13,
    line 93 = 42.25 - 21.13 = 21.12, line 95 = 6 x 63.83 = 382.98, line 96 = 755.00 - 382.98 =
    372.02, line 97 = the lesser of 21.12 and 372.02 = 21.12, line 98 = 42.25 + 21.12 = 63.37."""
    kinds = artifact_kinds()
    given = (
        *_given("30000", 1, "5000", None, pays=1),
        Artifact(kinds.kind(LINE_64), 1),
        *(Artifact(kinds.kind(f"ca-qc/schedule_k_spouse_month_{m}"), 1) for m in MONTHS[6:]),
    )
    (sheet,) = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2025, given))[
        "ca-qc/tp1_schedule_k"
    ]

    assert figures(sheet, "76", "92", "93", "95", "96", "97", "98") == {
        "76": D("6.00"),
        "92": D("21.13"),
        "93": D("21.12"),
        "95": D("382.98"),
        "96": D("372.02"),
        "97": D("21.12"),
        "98": D("63.37"),
    }


def test_the_spouse_premium_reaches_tp1_line_447_the_take_home_and_both_rates() -> None:
    request = TaxCalculationRequest(QUEBEC, 2025, _given("30000", 1, "5000", None, pays=1))
    (totals,) = build_tax_computation().compute(request)["ca-qc/tp1_totals"]
    answer = build_take_home().compute(
        TakeHomeRequest(
            QUEBEC,
            2025,
            D("30000"),
            include_rates=True,
            inputs={PARTNER: D("5000"), LINE_275: D("5000"), SPOUSE: 1, PAYS: 1},
        )
    )

    assert totals.get(TP1_DRUG_INSURANCE_PREMIUM_LINE_447).value == D("84.50")
    assert answer.take_home == D("26314.14")
    assert answer.average_tax_rate is not None
    assert answer.average_tax_rate.value == D("0.1229")
    assert answer.marginal_tax_rate is not None
    assert answer.marginal_tax_rate.value == D("0.2985")


@pytest.mark.parametrize(
    ("salary", "partner", "line_447", "take_home", "average", "marginal"),
    [
        ("30000", "0", "0.00", "26398.64", "0.1200", "0.2206"),
        ("30000", "5000", "42.25", "26356.39", "0.1215", "0.2595"),
        ("20000", "25000", "573.17", "17948.77", "0.1026", "0.3782"),
    ],
    ids=["A", "B", "C"],
)
def test_the_premium_reaches_tp1_line_447_the_take_home_and_both_rates(
    salary: str, partner: str, line_447: str, take_home: str, average: str, marginal: str
) -> None:
    request = TaxCalculationRequest(QUEBEC, 2025, _given(salary, 1, partner, None))
    (totals,) = build_tax_computation().compute(request)["ca-qc/tp1_totals"]
    answer = build_take_home().compute(
        TakeHomeRequest(
            QUEBEC,
            2025,
            D(salary),
            include_rates=True,
            inputs={PARTNER: D(partner), LINE_275: D(partner), SPOUSE: 1},
        )
    )

    assert totals.get(TP1_DRUG_INSURANCE_PREMIUM_LINE_447).value == D(line_447)
    assert answer.take_home == D(take_home)
    assert answer.average_tax_rate is not None
    assert answer.average_tax_rate.value == D(average)
    assert answer.marginal_tax_rate is not None
    assert answer.marginal_tax_rate.value == D(marginal)
