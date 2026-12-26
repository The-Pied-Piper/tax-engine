"""Form MB479 (2025 and 2026) lines 28, 39 and 52 for a filer who was not a resident of Manitoba at
the end of the year: the real Manitoba manifest composed end to end.

Form MB479 (CRA 5007-TC) prints no residency condition on the housing credits. The Manitoba guide,
CRA 5007-PC: "Complete Form MB479 if you were a resident of Manitoba at the end of the year" and,
for the homeowners and the renters affordability tax credits, "You can claim this credit if you met
all of the following conditions: You were a resident of Manitoba at the end of the year". The yes or
no answer that line 7 already reads (`ca-mb/mb479_not_resident_line_7`) takes the homeowners
credit (line 28), the renters credit (line 39) and the seniors school tax rebate (line 52) away too;
a blank answer counts as no. The 2026 datasets are provisional (the 2026 guide is not out)."""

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
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.registrations import artifact_kinds

D = Decimal
MB479 = "ca-mb/mb479"
NOT_RESIDENT = "ca-mb/mb479_not_resident_line_7"
LINE_28 = "ca-mb/mb479_homeowners_affordability_credit_line_28"
LINE_39 = "ca-mb/mb479_renters_credit_line_39"
LINE_52 = "ca-mb/mb479_seniors_school_tax_rebate_line_52"
HOMEOWNER = {
    "ca-mb/mb479_school_taxes_line_20": "3000",
    "ca-mb/mb479_homeowners_advance_line_21": "0",
    "ca-mb/mb479_days_at_address_line_24": "365",
}
RENTER = {"ca-mb/mb479_rent_paid_line_30": "9000", "ca-mb/mb479_months_rented_line_37": "12"}


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _mb479(
    year: int, birth_year: int, given: dict[str, str], not_resident: int | None
) -> Worksheet:
    artifacts: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("30000")),
        Artifact(BIRTH_YEAR, birth_year),
    ]
    for name, value in given.items():
        kind = artifact_kinds().kind(name)
        assert isinstance(kind, AmountKind)
        artifacts.append(Artifact(kind, D(value)))
    if not_resident is not None:
        answer = artifact_kinds().kind(NOT_RESIDENT)
        assert isinstance(answer, CountKind)
        artifacts.append(Artifact(answer, not_resident))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), year, tuple(artifacts))
    )
    (mb479,) = worksheets[MB479]
    return mb479


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("line", "birth_year", "given"),
    [(LINE_28, 1980, HOMEOWNER), (LINE_39, 1980, RENTER), (LINE_52, 1950, HOMEOWNER)],
)
def test_a_filer_not_resident_at_the_end_of_the_year_has_no_housing_credit(
    year: int, line: str, birth_year: int, given: dict[str, str]
) -> None:
    resident = _mb479(year, birth_year, given, None)
    not_resident = _mb479(year, birth_year, given, 1)
    answered_no = _mb479(year, birth_year, given, 0)

    assert _figure(resident, line) > D("0")
    assert _figure(answered_no, line) == _figure(resident, line)
    assert _figure(not_resident, line) == D("0.00")
