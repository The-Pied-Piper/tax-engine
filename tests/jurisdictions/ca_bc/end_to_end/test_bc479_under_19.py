"""Form BC479 (2025 and 2026) lines 9, 44 and 45 for a filer under 19 at the end of the year: the
real British Columbia manifest composed end to end, the salary and the year of birth the only
inputs (and the months of rent for line 44).

Form BC479 (CRA 5010-TC) line 9 prints no age condition. The BC guide, CRA 5010-PC (Form BC479,
Sales tax credit): "You can claim this credit if, on December 31, 2025, you were a resident of
British Columbia and you met any of the following conditions: You were 19 years of age or older /
You had a spouse or common-law partner / You were a parent of a child". A filer under 19 with no
spouse and no child has no sales tax credit and line 45 (the British Columbia credits) is 0.00; the
optional answers that they had a spouse or common-law partner, or were a parent, give the credits
as for a filer 19 or older. A filer 19 or older (born 1980) is unchanged, and one born in 1955
still has the basic line: the basic credit of 75.00 less 2% of the net income over 15,000.00, which
is 75.00 at a salary of $10,000, 27.80 at $17,500 (the net income is the salary less the enhanced
CPP contributions the filer pays) and 0.00 at $20,000. The 2026 datasets are provisional (the 2026
guide is not yet published). The renter's tax credit (line 44) has the same condition in the same
guide: "You are 19 years of age or older, or married or in a common-law partnership, or a parent of
a child". A filer under 19 with no spouse or child and 12 months of rent paid has 0.00 on line 44;
one 19 or older has 400.00 at $17,000."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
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
from tax_engine.jurisdictions.ca_bc.catalog import BC479_RENTERS_MONTHS_LINE_37
from tax_engine.registrations import artifact_kinds

D = Decimal
BC479 = "ca-bc/bc479"
LINE_9 = "ca-bc/bc479_basic_sales_tax_credit_line_9"
LINE_44 = "ca-bc/bc479_renters_credit_line_44"
LINE_45 = "ca-bc/bc479_british_columbia_credits_line_45"


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _bc479(
    year: int,
    salary: str,
    birth_year: int,
    months: int | None = None,
    spouse: int | None = None,
    parent: int | None = None,
) -> Worksheet:
    rent = () if months is None else (Artifact(BC479_RENTERS_MONTHS_LINE_37, months),)
    if spouse is not None:
        rent = (
            *rent,
            Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse),
            Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)),
        )
    if parent is not None:
        rent = (*rent, Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-BC"),
            year,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, birth_year), *rent),
        )
    )
    (bc479,) = worksheets[BC479]
    return bc479


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", ["5000", "10000", "17500"])
@pytest.mark.parametrize("age", [0, 10, 16, 18])
def test_a_filer_under_19_has_no_sales_tax_credit_and_no_british_columbia_credits(
    year: int, salary: str, age: int
) -> None:
    sheet = _bc479(year, salary, year - age)

    assert _figure(sheet, LINE_9) == D("0.00")
    assert _figure(sheet, LINE_45) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("salary", "credits"), [("10000", "75.00"), ("17500", "27.80"), ("20000", "0.00")]
)
def test_a_filer_born_in_1980_is_unchanged(year: int, salary: str, credits: str) -> None:
    sheet = _bc479(year, salary, 1980)

    assert _figure(sheet, LINE_9) == D("75.00")
    assert _figure(sheet, LINE_45) == D(credits)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", ["10000", "17500"])
def test_a_filer_born_in_1955_still_has_the_basic_line(year: int, salary: str) -> None:
    assert _figure(_bc479(year, salary, 1955), LINE_9) == D("75.00")


@pytest.mark.parametrize(
    ("year", "birth_year", "expected"),
    [(2025, 2006, "75.00"), (2025, 2007, "0.00"), (2026, 2007, "75.00"), (2026, 2008, "0.00")],
)
def test_the_cutoff_year_moves_with_the_tax_year(year: int, birth_year: int, expected: str) -> None:
    assert _figure(_bc479(year, "10000", birth_year), LINE_9) == D(expected)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("age", "credit"), [(0, "0.00"), (17, "0.00"), (18, "0.00"), (19, "400.00")]
)
def test_the_renters_tax_credit_needs_the_filer_to_be_19_at_the_end_of_the_year(
    year: int, age: int, credit: str
) -> None:
    assert str(_figure(_bc479(year, "17000", year - age, 12), LINE_44)) == credit


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("spouse", "parent"), [(1, None), (None, 1), (1, 1)])
def test_a_filer_under_19_with_a_spouse_or_a_child_has_the_credits_of_a_filer_19_or_older(
    year: int, spouse: int | None, parent: int | None
) -> None:
    sheet = _bc479(year, "17000", year - 17, 12, spouse, parent)

    assert _figure(sheet, LINE_9) == D("75.00")
    assert _figure(sheet, LINE_44) == D("400.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_filer_under_19_who_answers_no_to_both_has_no_credits(year: int) -> None:
    sheet = _bc479(year, "17000", year - 17, 12, 0, 0)

    assert _figure(sheet, LINE_9) == D("0.00")
    assert _figure(sheet, LINE_44) == D("0.00")
    assert _figure(sheet, LINE_45) == D("0.00")
