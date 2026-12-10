"""A year of birth after the tax year is refused, not read as under 18.

`ca/birth_year` is the T1's input; the check (`core/count_at_most_figure` against the dataset
`ca/latest_birth_year`, the tax year) runs in the federal T1 form of the lines the provinces copy
and in Quebec's own T1 birth-year form. The real registered engine is run end to end.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR


def _compute(code: str, tax_year: int, birth_year: int) -> None:
    build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode(code),
            tax_year,
            (Artifact(EMPLOYMENT_INCOME, Decimal("50000")), Artifact(BIRTH_YEAR, birth_year)),
        )
    )


@pytest.mark.parametrize("code", ["CA-ON", "CA-QC"])
@pytest.mark.parametrize("tax_year", [2025, 2026])
def test_a_year_of_birth_after_the_tax_year_is_refused(code: str, tax_year: int) -> None:
    with pytest.raises(InputAboveBoundError, match=f"ca/birth_year {tax_year + 1} is above"):
        _compute(code, tax_year, tax_year + 1)


@pytest.mark.parametrize("code", ["CA-ON", "CA-QC"])
def test_a_year_of_birth_in_the_tax_year_is_accepted(code: str) -> None:
    _compute(code, 2025, 2025)
