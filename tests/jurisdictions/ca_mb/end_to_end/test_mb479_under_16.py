"""Form MB479 (2025) lines 28, 39 and 40 for a filer under 16 at the end of the year: the real
Manitoba manifest composed end to end, the salary, the year of birth and the typed lines the only
inputs.

Form MB479 (CRA 5007-TC) prints no age condition on the homeowners or the renters credit. The
Manitoba guide, CRA 5007-PC (homeowners and renters affordability tax credits): "You were 16 years
of age or older at the end of the year". A filer under 16 has 0.00 on line 28, on line 39 and so on
line 40; a filer born in 2009 (16 at the end of 2025), and one who leaves the year of birth out, are
unchanged."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.registrations import artifact_kinds

D = Decimal
MB479 = "ca-mb/mb479"
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
ADVANCE = "ca-mb/mb479_homeowners_advance_line_21"
DAYS = "ca-mb/mb479_days_at_address_line_24"
RENT = "ca-mb/mb479_rent_paid_line_30"
MONTHS = "ca-mb/mb479_months_rented_line_37"
LINE_28 = "ca-mb/mb479_homeowners_affordability_credit_line_28"
LINE_39 = "ca-mb/mb479_renters_credit_line_39"
LINE_40 = "ca-mb/mb479_homeowners_and_renters_credits_line_40"


def _amount(name: str) -> AmountKind:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return kind


def _mb479(birth_year: int | None) -> Worksheet:
    given = {SCHOOL_TAXES: "2000", ADVANCE: "0", DAYS: "365", RENT: "9000", MONTHS: "12"}
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    artifacts += [Artifact(_amount(name), D(value)) for name, value in given.items()]
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(artifacts))
    )
    (mb479,) = worksheets[MB479]
    return mb479


def _figure(sheet: Worksheet, name: str) -> Decimal:
    return sheet.get(_amount(name)).value


@pytest.mark.parametrize("birth_year", [2010, 2013, 2025])
def test_a_filer_under_16_has_no_homeowners_or_renters_credit(birth_year: int) -> None:
    sheet = _mb479(birth_year)

    assert _figure(sheet, LINE_28) == D("0.00")
    assert _figure(sheet, LINE_39) == D("0.00")
    assert _figure(sheet, LINE_40) == D("0.00")


@pytest.mark.parametrize("birth_year", [None, 2009, 1980])
def test_a_filer_16_or_older_or_with_no_birth_year_is_unchanged(birth_year: int | None) -> None:
    sheet = _mb479(birth_year)

    assert _figure(sheet, LINE_28) == D("1500.00")
    assert _figure(sheet, LINE_39) == D("574.92")
    assert _figure(sheet, LINE_40) == D("2074.92")
