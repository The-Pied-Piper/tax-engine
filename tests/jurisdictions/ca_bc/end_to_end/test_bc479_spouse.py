"""Form BC479 (2025 and 2026) lines 7, 10, 11 and 13 for a filer with a spouse or common-law partner
on December 31: the real British Columbia manifest composed end to end, the salary and the partner
answer the only inputs.

Form text (Form BC479, CRA 5010-TC): "Line 7: If you had a spouse or common-law partner on December
31, 2025, enter $18,000. If not, enter $15,000."; "Line 10 and line 60350: Additional credit for
your spouse or common-law partner Claim $75"; "Line 11: Line 9 plus line 10"; "Line 12: Amount from
line 8 multiplied by 2%"; "Line 13: Line 11 minus line 12 (if negative, enter "0")". Hand-computed
from the printed form with the partner's income left out (so line 6 is the filer's net income, the
salary less the enhanced CPP contributions): at a salary of $5,000 line 8 is 0.00 and line 13 is
150.00; at $20,000 line 6 is 19,835.00, line 8 is 1,835.00, line 12 is 36.70 and line 13 is 113.30;
at $30,000 it is 0.00. Without a partner, lines 7 and 11 are 15,000.00 and 75.00. The 2026 datasets
are provisional.
"""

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
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import SPOUSE_NET_INCOME_LINE_4
from tax_engine.registrations import artifact_kinds

D = Decimal
LINE_7 = "ca-bc/bc479_threshold_line_7"
LINE_10 = "ca-bc/bc479_spouse_credit_line_10"
LINE_11 = "ca-bc/bc479_credit_before_reduction_line_11"
LINE_13 = "ca-bc/bc479_sales_tax_credit_line_13"


def _figures(year: int, salary: str, partner: int) -> tuple[Decimal, ...]:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-BC"),
            year,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, partner),
                Artifact(SPOUSE_NET_INCOME_LINE_4, D(0)),
            ),
        )
    )
    (sheet,) = worksheets["ca-bc/bc479"]
    return tuple(_figure(sheet, name) for name in (LINE_7, LINE_10, LINE_11, LINE_13))


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("salary", "partner", "expected"),
    [
        ("5000", 1, ("18000.00", "75.00", "150.00", "150.00")),
        ("20000", 1, ("18000.00", "75.00", "150.00", "113.30")),
        ("30000", 1, ("18000.00", "75.00", "150.00", "0.00")),
        ("5000", 0, ("15000.00", "0.00", "75.00", "75.00")),
        ("20000", 0, ("15000.00", "0.00", "75.00", "0.00")),
    ],
)
def test_the_sales_tax_credit_lines_with_and_without_a_partner(
    year: int, salary: str, partner: int, expected: tuple[str, ...]
) -> None:
    assert _figures(year, salary, partner) == tuple(D(figure) for figure in expected)
