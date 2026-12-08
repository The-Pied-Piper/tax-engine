"""Form BC479 line 44 (the renter's tax credit) with the months of line 37, end to end: the
registered engine composed over the real British Columbia manifest, for tax years 2025 and 2026.

Form text (British Columbia Tax Information for 2025, CRA 5010-PC, section "British Columbia
renter's tax credit"): "You rented and occupied a rental unit for at least six months in the
calendar year in British Columbia". Form BC479 (CRA 5010-TC) line 44: "If you qualify, and your
adjusted family net income, on line 6 of page 1, is less than $64,764, enter $400 on line 60576. If
the adjusted family net income is between $64,764 and $84,764, complete lines 38 to 43 below and
enter the result on line 44."

Rent paid for 5 months gives 0.00; 6 months gives the credit. The salary of $17,000 is below the
$64,764 threshold (400.00); at $70,000 the net income of line 6 is 69,335.00, so line 41 is 4,571.00
and line 43 is 91.42, giving 308.58. The 2026 figures follow the provisional 2026 datasets, carried
from 2025. The figures were computed by hand from the printed lines, not an official example.

The guide's age condition (5010-PC: "You are 19 years of age or older, or married or in a common-law
partnership, or a parent of a child") is read from the optional year of birth: a filer who is 17 at
the end of the year gets 0.00 with 12 months of rent, a filer who is 19 gets the credit, and a
request without the year is unchanged.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_bc.catalog import BC479_RENTERS_MONTHS_LINE_37
from tax_engine.registrations import artifact_kinds

D = Decimal
BRITISH_COLUMBIA = JurisdictionCode("CA-BC")
LINE_44 = "ca-bc/bc479_renters_credit_line_44"


def _line_44(year: int, salary: str, months: int, birth_year: int | None = None) -> Decimal:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            BRITISH_COLUMBIA,
            year,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(BC479_RENTERS_MONTHS_LINE_37, months),
                *(() if birth_year is None else (Artifact(BIRTH_YEAR, birth_year),)),
            ),
        ),
    )
    (bc479,) = worksheets["ca-bc/bc479"]
    kind = artifact_kinds().kind(LINE_44)
    assert isinstance(kind, AmountKind)
    return bc479.get(kind).value


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("salary", "credit"), [("17000", "400.00"), ("70000", "308.58")])
def test_line_44_is_zero_for_five_months_and_the_credit_for_six(
    year: int, salary: str, credit: str
) -> None:
    five = _line_44(year, salary, 5)
    six = _line_44(year, salary, 6)

    assert str(five) == "0.00"
    assert six == D(credit)
    assert str(six) == credit


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("age", "credit"), [(17, "0.00"), (18, "0.00"), (19, "400.00")])
def test_line_44_needs_the_filer_to_be_19_at_the_end_of_the_year(
    year: int, age: int, credit: str
) -> None:
    assert str(_line_44(year, "17000", 12, year - age)) == credit
    assert str(_line_44(year, "17000", 12)) == "400.00"
