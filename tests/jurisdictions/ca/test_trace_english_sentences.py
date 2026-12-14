"""Unit tests for the English text of the federal Canada trace lines, with made-up kinds."""

from __future__ import annotations

from decimal import Decimal

import tax_engine.jurisdictions.ca.trace_english  # noqa: F401  (registers the renderers)
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.blank import BLANK
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import NO_ROUNDING, RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.parameter_shapes.contribution_tier import ContributionTier
from tax_engine.jurisdictions.ca.trace import (
    AmountByCountLine,
    ChildUnderAgeLine,
    ContributionTierLine,
    MonthsFromBirthMonthLine,
    MonthsUnderAgeLine,
)

D = Decimal
OUT = AmountKind("ex/contribution")
EARNINGS = AmountKind("ex/earnings")
CHILDREN = CountKind("ex/children")
MONTHS = CountKind("ex/months")
FLAG = CountKind("ex/flag")
BIRTH_MONTH = CountKind("ex/birth_month")
BIRTH_YEAR = CountKind("ex/birth_year")
BIRTH_DAY = CountKind("ex/birth_day")
ELIGIBLE_MONTHS = AmountKind("ex/eligible_months")
CENT = RoundTo(increment=D("0.01"), mode=RoundingMode.HALF_UP)


def test_a_contribution_tier() -> None:
    tier = ContributionTier(Rate(D("0.0595")), D("3500"), D("68500"), D("3867.50"))
    line = ContributionTierLine(OUT, EARNINGS, D("80000"), tier, CENT, D("65000"), D("3867.50"))

    assert EnglishTraceRenderer().render(line) == (
        "5.95% of the part of earnings (80000.00) between 3500.00 and 68500.00, which is "
        "65000.00, at most 3867.50, gives 3867.50 (rounded to the nearest cent)."
    )


def test_an_amount_by_count() -> None:
    line = AmountByCountLine(OUT, CHILDREN, 3, D("1200"), NO_ROUNDING, D("1200"))

    assert EnglishTraceRenderer().render(line) == (
        "Looking up children (3) in the table gives 1200.00 for contribution (not rounded)."
    )


def test_the_months_after_the_birth_month_when_the_flag_applies() -> None:
    line = MonthsFromBirthMonthLine(MONTHS, FLAG, 1, BIRTH_MONTH, 7, False, 5)

    assert (
        EnglishTraceRenderer().render(line)
        == "Birth month (7), because flag (1) applies, leaves 5 months after it."
    )


def test_the_months_after_are_12_when_the_flag_does_not_apply_or_the_month_is_blank() -> None:
    no_flag = MonthsFromBirthMonthLine(MONTHS, FLAG, 0, BIRTH_MONTH, 7, False, 12)
    no_month = MonthsFromBirthMonthLine(MONTHS, FLAG, 1, BIRTH_MONTH, BLANK, False, 12)

    assert EnglishTraceRenderer().render(no_flag) == "12, because flag (0) does not apply."
    assert EnglishTraceRenderer().render(no_month) == "12, because birth month is blank."


def test_the_months_up_to_and_including_the_birth_month() -> None:
    line = MonthsFromBirthMonthLine(MONTHS, FLAG, 1, BIRTH_MONTH, 7, True, 7)

    assert EnglishTraceRenderer().render(line) == (
        "Birth month (7), because flag (1) applies, leaves 7 months up to and including it."
    )


def test_the_months_under_the_age_from_the_date_of_birth() -> None:
    line = MonthsUnderAgeLine(
        ELIGIBLE_MONTHS, BIRTH_YEAR, 2025, BIRTH_MONTH, 3, BIRTH_DAY, 5, 6, 2025, D("9")
    )

    assert EnglishTraceRenderer().render(line) == (
        "Date of birth 2025-03-05: 9 months of 2025 start on or after it while the child is "
        "under 6 years of age."
    )


def test_the_child_under_the_age_at_some_time_in_the_year_from_the_date_of_birth() -> None:
    line = ChildUnderAgeLine(
        ELIGIBLE_MONTHS, BIRTH_YEAR, 2025, BIRTH_MONTH, 3, BIRTH_DAY, 5, 6, 2025, D("1")
    )

    assert EnglishTraceRenderer().render(line) == (
        "Date of birth 2025-03-05: under 6 years of age at some time in 2025, "
        "so the child counts (1)."
    )


def test_the_child_who_is_not_under_the_age_at_any_time_in_the_year() -> None:
    line = ChildUnderAgeLine(
        ELIGIBLE_MONTHS, BIRTH_YEAR, 2019, BIRTH_MONTH, 1, BIRTH_DAY, 1, 6, 2025, D("0")
    )

    assert EnglishTraceRenderer().render(line) == (
        "Date of birth 2019-01-01: not under 6 years of age at any time in 2025, "
        "so the child does not count (0)."
    )
