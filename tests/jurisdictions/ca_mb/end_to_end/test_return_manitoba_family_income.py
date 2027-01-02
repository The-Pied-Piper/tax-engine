"""MB479 (2025) line 6, family income, with a partner, through the real engine.

Form text (Form MB479, CRA 5007-TC): lines 1 to 5 have a "Column 1 You" and a "Column 2 Your spouse
or common-law partner" box; the Manitoba guide 5007-PC says to "complete columns 1 and 2 (lines 1 to
6 of Form MB479) using the information from your and your spouse's or common-law partner's returns".
The partner's net income is the one the T1 already asks. The figures are hand-computed from the
printed form, not a CRA example.
"""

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
from tax_engine.registrations import artifact_kinds

D = Decimal
LINE_6 = "ca-mb/mb479_family_income_line_6"
LINE_47900 = "ca/provincial_credits_line_47900"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
BIRTH_YEAR = "ca/birth_year"
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
DAYS = "ca-mb/mb479_days_at_address_line_24"
RENT = "ca-mb/mb479_rent_paid_line_30"
MONTHS = "ca-mb/mb479_months_rented_line_37"


def _amount(sheet: Worksheet, identifier: str) -> Decimal:
    kind = artifact_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return D(sheet.get(kind).value)


def _run(salary: str, given: dict[str, str]) -> tuple[Decimal, Decimal]:
    """Line 6 of MB479 and line 47900 of the T1 for the salary and the other answers."""
    kinds = artifact_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, answer in given.items():
        kind = kinds.kind(identifier)
        number = isinstance(kind, CountKind) or identifier == BIRTH_YEAR
        artifacts.append(Artifact(kind, int(answer) if number else D(answer)))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(artifacts))
    )
    (mb479,) = worksheets["ca-mb/mb479"]
    (t1,) = worksheets["ca/t1_tax_and_credits"]
    return _amount(mb479, LINE_6), _amount(t1, LINE_47900)


def _partner(net_income: str) -> dict[str, str]:
    return {SPOUSE: "1", PARTNER_NET_INCOME: net_income}


@pytest.mark.parametrize(
    ("salary", "given", "line_6", "line_47900"),
    [
        # 29,735 + 20,000: 390.00 of personal tax credit less 1% of line 6 (497.35) is 0.
        ("30000", _partner("20000"), "49735.00", "0.00"),
        # Age 75 homeowner, so no CPP deduction: the rebate falls with family income.
        (
            "25000",
            _partner("45000") | {BIRTH_YEAR: "1950", SCHOOL_TAXES: "2000", DAYS: "365"},
            "70000.00",
            "1500.00",
        ),
        # Age 75 renter.
        (
            "20000",
            _partner("30000") | {BIRTH_YEAR: "1950", RENT: "9000", MONTHS: "12"},
            "50000.00",
            "578.04",
        ),
    ],
)
def test_line_6_counts_the_partner_net_income(
    salary: str, given: dict[str, str], line_6: str, line_47900: str
) -> None:
    assert _run(salary, given) == (D(line_6), D(line_47900))


def test_without_a_partner_line_6_is_the_filer_alone() -> None:
    given = {BIRTH_YEAR: "1950", RENT: "9000", MONTHS: "12"}

    assert _run("20000", given) == (D("20000.00"), D("847.32"))
