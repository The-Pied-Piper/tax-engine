"""BC428 line 57 (donations and gifts) end to end, from Schedule 9 line 12 through Worksheet BC428.

British Columbia, the real manifest. Form text (CRA 5010-D, Worksheet BC428, "Line 58969 - Donations
and gifts"): line 1 is line 12 of the federal Schedule 9; line 2 is the lesser of line 1 and $200;
line 3 is line 1 less line 2; line 6 is the taxable income less 259,829.00, not below 0; line B is
the lesser of lines 3 and 6, times 20.5%; line C is line 3 less line B, times 16.8%; line D is
line 2 times 5.06%; line 10 adds them and is BC428 line 57. Hand-computed.

2025, $70,000 salary (taxable income below the threshold), Schedule 9 line 12 of 1,000: line 2 is
200, line 3 is 800, line 6 is 0, so line 7 is 0, line 8 is 800 x 16.8% = 134.40, line 9 is 200 x
5.06% = 10.12 and line 10 is 144.52. 2026 (provisional rates, line 9 at 5.60%): 134.40 + 11.20 =
145.60. With no donations the line is 0.00.

2025, $300,000 salary (taxable income 298,926.00), line 12 of 100,000: line 6 is 39,097.00, line B
is 39,097 x 20.5% = 8,014.885, 8,014.89; line C is 99,800 - 39,097 = 60,703, x 16.8% = 10,198.104,
10,198.10; line 9 is 10.12; line 10 is 18,223.11.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal


def _line_57(year: int, salary: str, line_12: str | None) -> Decimal:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if line_12 is not None:
        given.append(Artifact(kinds.kind("ca/donations_and_gifts_line_12"), D(line_12)))
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), year, tuple(given))
    )
    (sheet,) = sheets["ca-bc/bc428"]
    value = sheet.get(kinds.kind("ca-bc/worksheet_bc428_donations_line_10")).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("year", "salary", "line_12", "expected"),
    [
        (2025, "70000", None, "0.00"),
        (2025, "70000", "1000", "144.52"),
        (2026, "70000", "1000", "145.60"),
        (2025, "300000", "100000", "18223.11"),
    ],
)
def test_line_57_is_worksheet_line_10_from_schedule_9_line_12(
    year: int, salary: str, line_12: str | None, expected: str
) -> None:
    assert _line_57(year, salary, line_12) == D(expected)
