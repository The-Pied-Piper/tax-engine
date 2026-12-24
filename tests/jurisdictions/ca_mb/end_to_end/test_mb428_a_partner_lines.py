"""Schedule MB428-A (2025) lines 5 and 6 and the line 10 sum, through the real engine, from typed
partner figures on Schedule MB(S2).

Form text (CRA 5007-a-25e.txt): "Line 5 and line 60700: Age amount for spouse or common-law partner
who was born in 1960 or earlier Claim $2,065"; "Line 6 and line 60710: Disability amount for spouse
or common-law partner Claim $2,752". Guide 5007-pc, page 9: line 5 is claimed when the schedule's
line 1 is more than its line 11; line 6 when its line 3 is claimed and its line 12 is more than its
line 4 (taken as printed).

Hand-computed. Partner born 1950 with no income: S2 line 1 is 1,234.50 and line 11 is 0.00, so
line 5 is 2,065.00; line 3 is 1,500.75 and line 12 is 2,735.25, more than line 4 (0.00), so line 6
is 2,752.00; line 10 is 2,065.00 + 2,065.00 + 2,752.00 = 6,882.00. Taxable income of 1,500.75
against an age amount of 1,500.75 leaves line 11 equal to line 1, so line 5 is 0.00; the schedule's
line 5 is 4,500.75 and its line 12 is 3,000.00, more than line 4 (0.00), so line 6 is 2,752.00 and
line 10 is 2,065.00 + 2,752.00 = 4,817.00. A disability amount of 1,500.00 and tuition of 1,500.00
with taxable income of 1,500.00 give line 5 of 3,000.00 and line 11 of 1,500.00, so line 12 is
1,500.00, equal to line 4: line 6 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_mb.catalog as mb
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import PARTNER_BIRTH_YEAR

D = Decimal
NO_INCOME = {
    "spouse_taxable_income_line_6_input": "0",
    "line_7_input": "0",
    "line_8_input": "0",
    "line_9_input": "0",
}


def _line(figures: dict[str, str], partner_birth_year: int | None, kind: AmountKind) -> Decimal:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(mb, f"MB428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca-mb/mb428_a"]
    value: Decimal = sheet.get(kind).value
    return value


@pytest.mark.parametrize(
    ("figures", "year", "line_5", "line_6", "line_10"),
    [
        # No partner figures: nothing to claim.
        ({}, None, "0.00", "0.00", "2065.00"),
        # No income: both transfers are claimed whole.
        (
            {
                **NO_INCOME,
                "age_amount_line_1_input": "1234.50",
                "disability_amount_line_3": "1500.75",
            },
            1950,
            "2065.00",
            "2752.00",
            "6882.00",
        ),
        # Income as high as their age amount leaves nothing of it to transfer (line 1 is not more
        # than line 11): line 5 is 0.00; the disability amount still transfers (line 12 above 4).
        (
            {
                "age_amount_line_1_input": "1500.75",
                "disability_amount_line_3": "3000.00",
                "spouse_taxable_income_line_6_input": "1500.75",
                "line_7_input": "0",
                "line_8_input": "0",
                "line_9_input": "0",
            },
            1950,
            "0.00",
            "2752.00",
            "4817.00",
        ),
        # Line 12 is not more than line 4 (tuition): line 6 is 0.00.
        (
            {
                **NO_INCOME,
                "spouse_taxable_income_line_6_input": "1500.00",
                "disability_amount_line_3": "1500.00",
                "tuition_amount_line_4": "1500.00",
            },
            None,
            "0.00",
            "0.00",
            "2065.00",
        ),
    ],
)
def test_lines_5_and_6_follow_the_schedule_and_line_10_adds_them(
    figures: dict[str, str], year: int | None, line_5: str, line_6: str, line_10: str
) -> None:
    assert _line(figures, year, mb.MB428_A_PARTNER_AGE_AMOUNT_LINE_5) == D(line_5)
    assert _line(figures, year, mb.MB428_A_PARTNER_DISABILITY_AMOUNT_LINE_6) == D(line_6)
    assert _line(figures, year, mb.MB428_A_LINE_10) == D(line_10)
