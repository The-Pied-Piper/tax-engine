"""Form NS428 (2025 and 2026) lines 65 to 85 for a filer under 19 at the end of the year: the real
Nova Scotia manifest composed end to end, the salary and the year of birth the only inputs.

The Nova Scotia guide, CRA 5003-PC: "You can claim the Nova Scotia low-income tax reduction if you
were a resident of Nova Scotia on December 31, 2025, and any of the following conditions applied to
you: You were 19 years of age or older / You had a spouse or common-law partner / You were a
parent". A filer under 19 with no spouse and no child has no reduction (line 84 is 0.00); a filer
19 or older, or with a spouse or a child, is unchanged. The 2026 dataset is provisional (the 2026
guide is not yet published).
"""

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
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tax_engine.jurisdictions.ca_ns.catalog import (
    NS428_CONFINED_TO_INSTITUTION_LINE_78,
    NS428_SPOUSE_CLAIMING_REDUCTION,
)
from tax_engine.registrations import artifact_kinds

D = Decimal
NS428 = "ca-ns/ns428"
LINE_84 = "ca-ns/ns428_low_income_reduction_line_84"


def _line_84(
    year: int,
    birth_year: int | None,
    spouse: int | None = None,
    parent: int | None = None,
    partner_claiming: int | None = None,
    prison: int | None = None,
) -> Decimal:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("18000"))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    if spouse is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
        artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    if partner_claiming is not None:
        artifacts.append(Artifact(NS428_SPOUSE_CLAIMING_REDUCTION, partner_claiming))
    if prison is not None:
        artifacts.append(Artifact(NS428_CONFINED_TO_INSTITUTION_LINE_78, prison))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NS"), year, tuple(artifacts))
    )
    (ns428,) = worksheets[NS428]
    return _figure(ns428)


def _figure(sheet: Worksheet) -> Decimal:
    kind = artifact_kinds().kind(LINE_84)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("age", [0, 10, 17, 18])
def test_a_filer_under_19_has_no_low_income_reduction(year: int, age: int) -> None:
    assert _line_84(year, year - age) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_filer_under_19_with_a_spouse_or_a_child_is_unchanged(year: int) -> None:
    assert _line_84(year, year - 17, spouse=1) == D("450.00")
    assert _line_84(year, year - 17, parent=1) == D("150.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_filer_19_or_older_and_a_blank_year_are_unchanged(year: int) -> None:
    assert _line_84(year, year - 19) > D("0.00")
    assert _line_84(year, None) > D("0.00")


@pytest.mark.parametrize(
    ("year", "birth_year", "claims"),
    [(2025, 2006, True), (2025, 2007, False), (2026, 2007, True), (2026, 2008, False)],
)
def test_the_cutoff_year_moves_with_the_tax_year(year: int, birth_year: int, claims: bool) -> None:
    assert (_line_84(year, birth_year) > D("0.00")) is claims


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_reduction_is_0_when_the_partner_claims_it(year: int) -> None:
    """Guide 5003-PC: "you and your spouse or common-law partner need to decide who will claim the
    low-income tax reduction". Yes is 0.00; no or blank is unchanged."""
    assert _line_84(year, year - 30, partner_claiming=1) == D("0.00")
    assert _line_84(year, year - 30, partner_claiming=0) > D("0.00")
    assert _line_84(year, year - 30) > D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_reduction_is_0_when_the_filer_was_confined_to_a_prison(year: int) -> None:
    """Guide 5003-PC: "You cannot claim the tax reduction if, on December 31, 2025, you were
    confined to a prison or a similar institution for a total of more than six months during 2025".
    Yes is 0.00; no or blank is unchanged."""
    assert _line_84(year, year - 30, prison=1) == D("0.00")
    assert _line_84(year, year - 30, prison=0) > D("0.00")
