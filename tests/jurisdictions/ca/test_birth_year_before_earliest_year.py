"""A year of birth more than 120 years before the tax year is refused, not read as 70 or older.

`ca/birth_year` is the T1's input; the check (`core/count_at_least_figure` against the dataset
`ca/earliest_birth_year`, the tax year less 120) runs in the federal T1 form of the lines the
provinces copy and in Quebec's own T1 birth-year form, after the latest-year check, so its message
names that check's result `ca/birth_year_not_too_late`. The real engine is run end to end.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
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
def test_a_year_of_birth_more_than_120_years_back_is_refused(code: str, tax_year: int) -> None:
    earliest = tax_year - 120
    refused = f"ca/birth_year_not_too_late {earliest - 1} is below"
    _compute(code, tax_year, earliest)
    with pytest.raises(InputBelowBoundError, match=f"{refused} ca/earliest_birth_year {earliest}"):
        _compute(code, tax_year, earliest - 1)


def test_a_year_of_birth_of_zero_is_refused() -> None:
    with pytest.raises(InputBelowBoundError, match="ca/birth_year_not_too_late 0 is below"):
        _compute("CA-ON", 2025, 0)
