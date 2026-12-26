"""Form MB479 (2025 and 2026) line 7 and line 81 for a filer under 19 at the end of the year: the
real Manitoba manifest composed end to end, the salary and the year of birth the only inputs.

Form MB479 (CRA 5007-TC) line 7 prints no age condition. The Manitoba guide, CRA 5007-PC (Form
MB479, Personal tax credit): "If you were under 19 years of age at the end of the year, you can
only claim this credit if one of the following applies to you: You had a spouse or common-law
partner / You were a parent / You can claim the Manitoba homeowners affordability tax credit on
your 2025 return". A filer under 19 with no spouse and no child has no basic credit and line 81
(the Manitoba credits) is 0.00, unless the optional spouse or parent answers say otherwise or the
homeowners condition holds: a filer aged 16 to 18 with school tax paid on a principal residence
(MB479 line 20 and days at the address on line 24, so line 26 above 0) has the basic credit of
195.00 on line 7; under 16 does not (the guide's homeowners credit needs "You were 16 years of age
or older at the end of the year"), and a yes to any of the six
non-qualifying conditions of the guide (the optional answers of line 7) takes it away.
A filer 19 or
older (born 1980) is unchanged,
and one born in 1955 still has the basic line: the basic credit of 195.00 less 1% of the family
income over the threshold, 95.65 at a salary of $10,000 and 0.00 at $20,000. The 2026 datasets are
provisional (the 2026 guide is not yet published)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tax_engine.registrations import artifact_kinds

D = Decimal
MB479 = "ca-mb/mb479"
LINE_7 = "ca-mb/mb479_basic_credit_line_7"
LINE_81 = "ca-mb/mb479_manitoba_credits_line_81"
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
ADVANCE = "ca-mb/mb479_homeowners_advance_line_21"
DAYS = "ca-mb/mb479_days_at_address_line_24"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _mb479(
    year: int,
    salary: str,
    birth_year: int,
    spouse: int | None = None,
    parent: int | None = None,
    **homeowner: str,
) -> Worksheet:
    """The MB479 sheet; `homeowner` gives lines 20, 21 and 24 by the keys school, advance, days;
    `spouse` and `parent` are the T1's optional yes or no answers."""
    identifiers = {"school": SCHOOL_TAXES, "advance": ADVANCE, "days": DAYS}
    artifacts: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(BIRTH_YEAR, birth_year),
    ]
    for key, value in homeowner.items():
        kind = artifact_kinds().kind(identifiers[key])
        assert isinstance(kind, AmountKind)
        artifacts.append(Artifact(kind, D(value)))
    if spouse is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), year, tuple(artifacts))
    )
    (mb479,) = worksheets[MB479]
    return mb479


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", ["5000", "10000", "17500"])
@pytest.mark.parametrize("age", [0, 10, 16, 18])
def test_a_filer_under_19_has_no_basic_credit_and_no_manitoba_credits(
    year: int, salary: str, age: int
) -> None:
    sheet = _mb479(year, salary, year - age)

    assert _figure(sheet, LINE_7) == D("0.00")
    assert _figure(sheet, LINE_81) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("salary", "credits"), [("5000", "145.15"), ("10000", "95.65"), ("20000", "0.00")]
)
def test_a_filer_born_in_1980_is_unchanged(year: int, salary: str, credits: str) -> None:
    sheet = _mb479(year, salary, 1980)

    assert _figure(sheet, LINE_7) == D("195.00")
    assert _figure(sheet, LINE_81) == D(credits)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", ["10000", "17500"])
def test_a_filer_born_in_1955_still_has_the_basic_line(year: int, salary: str) -> None:
    assert _figure(_mb479(year, salary, 1955), LINE_7) == D("195.00")


@pytest.mark.parametrize(
    ("year", "birth_year", "expected"),
    [(2025, 2006, "195.00"), (2025, 2007, "0.00"), (2026, 2007, "195.00"), (2026, 2008, "0.00")],
)
def test_the_cutoff_year_moves_with_the_tax_year(year: int, birth_year: int, expected: str) -> None:
    assert _figure(_mb479(year, "10000", birth_year), LINE_7) == D(expected)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("age", [16, 17, 18])
def test_a_homeowner_aged_16_to_18_has_the_basic_credit(year: int, age: int) -> None:
    sheet = _mb479(year, "10000", year - age, school="1800", days="200")

    assert _figure(sheet, LINE_7) == D("195.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("age", [10, 15])
def test_a_homeowner_under_16_has_no_basic_credit(year: int, age: int) -> None:
    sheet = _mb479(year, "10000", year - age, school="1800", days="200")

    assert _figure(sheet, LINE_7) == D("0.00")
    assert _figure(sheet, LINE_81) == D("0.00")


def test_a_homeowner_aged_17_whose_advance_paid_the_full_1500_still_has_the_basic_credit() -> None:
    sheet = _mb479(2025, "10000", 2008, school="2000", advance="1500", days="365")

    assert _figure(sheet, LINE_7) == D("195.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("spouse", "parent"), [(1, None), (None, 1), (1, 1)])
def test_a_filer_under_19_with_a_spouse_or_a_parent_has_the_credits_of_a_filer_19_or_older(
    year: int, spouse: int | None, parent: int | None
) -> None:
    sheet = _mb479(year, "10000", year - 17, spouse, parent)

    # Under 18 pays no CPP, so the family income is the whole salary: the credits less 1% of
    # 10,000.00. A parent claims 195.00 (line 7), 95.00 after the cut; a spouse adds the 195.00 of
    # line 9, 390.00 less 100.00, 290.00.
    assert _figure(sheet, LINE_7) == D("195.00")
    assert _figure(sheet, LINE_81) == D("290.00" if spouse else "95.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_filer_under_19_who_answers_no_to_both_has_no_credits(year: int) -> None:
    sheet = _mb479(year, "10000", year - 17, 0, 0)

    assert _figure(sheet, LINE_7) == D("0.00")
    assert _figure(sheet, LINE_81) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    "answer",
    [
        "ca-mb/mb479_claimed_as_dependant_line_7",
        "ca-mb/mb479_confined_to_institution_line_7",
        "ca-mb/mb479_spouse_transfer_line_7",
        "ca-mb/mb479_disability_transfer_line_7",
        "ca-mb/mb479_not_resident_line_7",
        "ca-mb/mb479_spouse_claiming_credit_line_7",
    ],
)
def test_a_yes_to_a_non_qualifying_condition_takes_the_basic_credit_away(
    year: int, answer: str
) -> None:
    kind = artifact_kinds().kind(answer)
    assert isinstance(kind, CountKind)
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-MB"),
            year,
            (
                Artifact(EMPLOYMENT_INCOME, D("10000")),
                Artifact(BIRTH_YEAR, 1980),
                Artifact(kind, 1),
            ),
        )
    )
    (sheet,) = worksheets["ca-mb/mb479"]

    assert _figure(sheet, LINE_7) == D("0.00")
