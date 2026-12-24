"""The partner's year of birth (`ca/partner_birth_year`) is checked as the filer's own is: a year
after the tax year or more than 120 years before it is refused, and the checks name the partner's
input. The real registered engine is run end to end (Manitoba reads the year on Schedule MB(S2)
line 1; its age flag is tested there).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError, InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import PARTNER_BIRTH_YEAR


def _compute(tax_year: int, partner_birth_year: int) -> None:
    build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-MB"),
            tax_year,
            (
                Artifact(EMPLOYMENT_INCOME, Decimal("50000")),
                Artifact(PARTNER_BIRTH_YEAR, partner_birth_year),
            ),
        )
    )


@pytest.mark.parametrize("tax_year", [2025, 2026])
def test_a_partner_year_of_birth_after_the_tax_year_is_refused(tax_year: int) -> None:
    _compute(tax_year, tax_year)
    with pytest.raises(
        InputAboveBoundError, match=f"ca/partner_birth_year {tax_year + 1} is above"
    ):
        _compute(tax_year, tax_year + 1)


@pytest.mark.parametrize("tax_year", [2025, 2026])
def test_a_partner_year_of_birth_more_than_120_years_back_is_refused(tax_year: int) -> None:
    earliest = tax_year - 120
    _compute(tax_year, earliest)
    with pytest.raises(
        InputBelowBoundError, match=f"ca/partner_birth_year {earliest - 1} is below"
    ):
        _compute(tax_year, earliest - 1)
