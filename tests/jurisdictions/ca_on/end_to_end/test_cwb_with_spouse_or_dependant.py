"""Schedule 6 lines 21, 24, 26, 27 and 28 for a filer with an eligible spouse or an eligible
dependant: the real manifests composed end to end, the salary and the two optional yes or no answers
(a spouse or common-law partner on 31 December, a parent of a child) the only inputs.

Schedule 6 (CRA 5000-S6, Alberta 5009-S6, Nunavut 5014-S6): line 21 "If you had an eligible
spouse or an eligible dependant, enter $2,813. If not, enter $1,633.";
line 24 "... enter $30,639. If not, enter $26,855."; line 26 "Rate 15%" (Nunavut: "If you had an
eligible spouse or an eligible dependant, enter 8%. If not, enter 4%."). Either answer is enough,
and the filer with neither takes the "If not" figures. The 2026 figures are provisional (the 2026
forms are not yet published).
The spouse's column 2 figures are optional inputs (working income, and net income as Schedule 5
asks it); left out they are 0.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import (
    CWB_BENEFIT_LINE_28,
    CWB_ELIGIBLE_DEPENDANT_LINE_38100,
    CWB_ELIGIBLE_SPOUSE_LINE_38101,
    CWB_MAXIMUM,
    CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30,
    CWB_PARTNER_SEPARATE_AND_APART_90_DAYS,
    CWB_REDUCTION_LINE_27,
    CWB_REDUCTION_RATE_LINE_26,
    CWB_REDUCTION_THRESHOLD,
    CWB_SECONDARY_EARNER_EXEMPTION,
    CWB_SPOUSE_WORKING_INCOME,
)
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tests.kinds import bundled_kinds

D = Decimal

# (jurisdiction, tax year): the figures for no eligible spouse or dependant, then for one.
# Each is line 21, line 24, line 26.
FIGURES = {
    ("CA-ON", 2025): ((D("1633"), D("26855"), D("0.15")), (D("2813"), D("30639"), D("0.15"))),
    ("CA-ON", 2026): ((D("1665"), D("27392"), D("0.15")), (D("2869"), D("31251"), D("0.15"))),
    ("CA-AB", 2025): ((D("1750"), D("26159"), D("0.15")), (D("2619"), D("32772"), D("0.15"))),
    ("CA-AB", 2026): ((D("1785"), D("26682"), D("0.15")), (D("2671"), D("33427"), D("0.15"))),
    ("CA-NU", 2025): ((D("1621"), D("26832"), D("0.04")), (D("2435"), D("36927"), D("0.08"))),
    ("CA-NU", 2026): ((D("1621"), D("26832"), D("0.04")), (D("2435"), D("36927"), D("0.08"))),
}


def _sheet(
    code: str,
    year: int,
    salary: str,
    spouse: int | None,
    parent: int | None,
    partner: str | None = None,
    line_38101: int | None = None,
    died_on_or_before_june_30: int | None = None,
    failed_condition: str | None = None,
) -> Any:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        artifacts.append(Artifact(CWB_SPOUSE_WORKING_INCOME, D(partner)))
        artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(partner)))
    if spouse is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        if spouse and partner is None:
            artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    if line_38101 is not None:
        artifacts.append(Artifact(CWB_ELIGIBLE_SPOUSE_LINE_38101, line_38101))
    if died_on_or_before_june_30 is not None:
        artifacts.append(Artifact(CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30, died_on_or_before_june_30))
    if failed_condition is not None:
        artifacts.append(Artifact(bundled_kinds().kind(failed_condition), 1))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode(code), year, tuple(artifacts))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet


@pytest.mark.parametrize(("code", "year"), list(FIGURES))
@pytest.mark.parametrize(
    ("spouse", "parent", "family"),
    [(None, None, False), (0, 0, False), (1, None, True), (None, 1, True), (1, 1, True)],
)
def test_lines_21_24_and_26_follow_the_spouse_and_parent_answers(
    code: str, year: int, spouse: int | None, parent: int | None, family: bool
) -> None:
    sheet = _sheet(code, year, "20000", spouse, parent)
    line_21, line_24, line_26 = FIGURES[(code, year)][1 if family else 0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    ("line_38101", "parent", "family"),
    [(0, None, False), (0, 1, True), (1, None, True), (None, None, True)],
)
def test_a_spouse_answered_no_on_line_38101_takes_the_no_spouse_figures(
    line_38101: int | None, parent: int | None, family: bool
) -> None:
    # A spouse or common-law partner of yes, who is not an eligible spouse (line 38101 answered no),
    # gives the "If not" figures of lines 21, 24 and 26 unless the filer is also a parent.
    sheet = _sheet("CA-ON", 2025, "20000", 1, parent, None, line_38101)
    line_21, line_24, line_26 = FIGURES[("CA-ON", 2025)][1 if family else 0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    ("died_on_or_before_june_30", "parent", "family"),
    [(1, None, False), (1, 1, True), (0, None, True), (None, None, True)],
)
def test_a_partner_who_died_on_or_before_june_30_takes_the_no_spouse_figures(
    died_on_or_before_june_30: int | None, parent: int | None, family: bool
) -> None:
    # A spouse or common-law partner of yes who died on or before June 30 is not an eligible spouse,
    # which gives the "If not" figures of lines 21, 24 and 26 unless the filer is also a parent.
    sheet = _sheet("CA-ON", 2025, "20000", 1, parent, None, None, died_on_or_before_june_30)
    line_21, line_24, line_26 = FIGURES[("CA-ON", 2025)][1 if family else 0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    ("code", "year", "spouse", "line_27", "line_28"),
    [
        # Net income 39,635.00. Federal 2025: (39,635 - 26,855) x 15% = 1,917.00 takes all of 1,633.
        ("CA-ON", 2025, 0, D("1917.00"), D("0.00")),
        # With a spouse: (39,635 - 30,639) x 15% = 1,349.40; 2,813 - 1,349.40 = 1,463.60.
        ("CA-ON", 2025, 1, D("1349.40"), D("1463.60")),
        # Alberta 2025: (39,635 - 32,772) x 15% = 1,029.45; 2,619 - 1,029.45 = 1,589.55.
        ("CA-AB", 2025, 1, D("1029.45"), D("1589.55")),
        # Nunavut 2025: (39,635 - 36,927) x 8% = 216.64; 2,435 - 216.64 = 2,218.36.
        ("CA-NU", 2025, 1, D("216.64"), D("2218.36")),
        # Nunavut 2025 without: (39,635 - 26,832) x 4% = 512.12; 1,621 - 512.12 = 1,108.88.
        ("CA-NU", 2025, 0, D("512.12"), D("1108.88")),
    ],
)
def test_the_reduction_and_the_benefit_use_the_family_threshold_and_rate(
    code: str, year: int, spouse: int, line_27: Decimal, line_28: Decimal
) -> None:
    sheet = _sheet(code, year, "40000", spouse, None)

    assert sheet.get(CWB_REDUCTION_LINE_27).value == line_27
    assert sheet.get(CWB_BENEFIT_LINE_28).value == line_28


def test_a_partner_with_working_income_moves_the_benefit_to_family_income() -> None:
    # A $20,000 salary (net income 19,835.00) and a partner with working and net income of 28,000.
    # Line 6: 48,000. Partner earns more, so line 14 is the lesser of your line 5 (20,000) and line
    # 12 (19,835), 19,835, held to the 16,386 maximum. Line 13: 19,835 + 28,000 = 47,835; line 15:
    # 47,835 - 16,386 = 31,449; line 25: 31,449 - 30,639 = 810; line 27: 15% = 121.50; line 28:
    # 2,813 - 121.50 = 2,691.50.
    sheet = _sheet("CA-ON", 2025, "20000", 1, None, "28000")

    assert sheet.get(CWB_SECONDARY_EARNER_EXEMPTION).value == D("16386.00")
    assert sheet.get(CWB_REDUCTION_LINE_27).value == D("121.50")
    assert sheet.get(CWB_BENEFIT_LINE_28).value == D("2691.50")


def test_a_couple_at_20000_and_15000_gets_the_family_maximum() -> None:
    # Line 6: 35,000, so line 20 (27% of 32,000 = 8,640) is above the 2,813 maximum. The partner
    # earns less, so line 14 is the lesser of the partner's line 5 and line 12 (15,000 each).
    # Line 15: 34,835 - 15,000 = 19,835, below the 30,639 threshold, so line 27 is 0 and line 28 is
    # the full 2,813.
    sheet = _sheet("CA-ON", 2025, "20000", 1, None, "15000")

    assert sheet.get(CWB_SECONDARY_EARNER_EXEMPTION).value == D("15000.00")
    assert sheet.get(CWB_REDUCTION_LINE_27).value == D("0.00")
    assert sheet.get(CWB_BENEFIT_LINE_28).value == D("2813.00")


@pytest.mark.parametrize(
    "condition", ["ca/cwb_partner_confined_90_days", "ca/cwb_partner_separate_and_apart_90_days"]
)
def test_a_partner_who_fails_a_printed_condition_takes_the_no_spouse_figures(
    condition: str,
) -> None:
    sheet = _sheet("CA-ON", 2025, "20000", 1, None, None, None, None, condition)
    line_21, line_24, line_26 = FIGURES[("CA-ON", 2025)][0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    "condition",
    ["ca/cwb_dependant_eligible_for_cwb", "ca/cwb_dependant_not_living_with_you_on_december_31"],
)
def test_a_dependant_who_fails_a_printed_condition_takes_the_no_dependant_figures(
    condition: str,
) -> None:
    sheet = _sheet("CA-ON", 2025, "20000", 0, 1, None, None, None, condition)
    line_21, line_24, line_26 = FIGURES[("CA-ON", 2025)][0]

    assert sheet.get(CWB_MAXIMUM).value == line_21
    assert sheet.get(CWB_REDUCTION_THRESHOLD).value == line_24
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == line_26


@pytest.mark.parametrize(
    ("died_on_or_before_june_30", "separate_and_apart", "parent", "benefit"),
    [
        (None, None, None, True),
        (1, None, None, False),
        (None, 1, None, False),
        (None, 1, 1, True),
    ],
)
def test_a_filer_under_19_resides_with_a_partner_only_if_not_separate_or_deceased(
    died_on_or_before_june_30: int | None,
    separate_and_apart: int | None,
    parent: int | None,
    benefit: bool,
) -> None:
    # Schedule 6 opens "19 years of age or older, or you resided with your spouse or common-law
    # partner or your child": a partner who died on or before June 30 or who was separate and apart
    # for 90 days including December 31 is not one the filer resided with.
    artifacts: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        Artifact(BIRTH_YEAR, 2009),
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
        Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)),
    ]
    if died_on_or_before_june_30 is not None:
        artifacts.append(Artifact(CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30, died_on_or_before_june_30))
    if separate_and_apart is not None:
        artifacts.append(Artifact(CWB_PARTNER_SEPARATE_AND_APART_90_DAYS, 1))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca/schedule_6"]

    assert (sheet.get(CWB_BENEFIT_LINE_28).value > 0) is benefit


def test_a_filer_under_19_whose_line_38100_answer_is_no_has_no_child_they_resided_with() -> None:
    # A parent answer of yes does not pass an under-19 filer when line 38100 says they have no
    # eligible dependant (a child under 19 who lived with them).
    def benefit(line_38100: int | None) -> Decimal:
        artifacts: list[Artifact[Any]] = [
            Artifact(EMPLOYMENT_INCOME, D("10000")),
            Artifact(BIRTH_YEAR, 2009),
            Artifact(PARENT_OF_A_CHILD, 1),
        ]
        if line_38100 is not None:
            artifacts.append(Artifact(CWB_ELIGIBLE_DEPENDANT_LINE_38100, line_38100))
        worksheets = build_tax_computation().compute(
            TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(artifacts))
        )
        (sheet,) = worksheets["ca/schedule_6"]
        return sheet.get(CWB_BENEFIT_LINE_28).value

    assert benefit(None) > 0
    assert benefit(1) > 0
    assert benefit(0) == 0


def test_a_filer_under_19_whose_partner_died_after_june_30_without_cohabiting_gets_nothing() -> (
    None
):
    artifacts: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        Artifact(BIRTH_YEAR, 2009),
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
        Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)),
        Artifact(
            bundled_kinds().kind(
                "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death"
            ),
            1,
        ),
    ]
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca/schedule_6"]

    assert sheet.get(CWB_BENEFIT_LINE_28).value == 0
