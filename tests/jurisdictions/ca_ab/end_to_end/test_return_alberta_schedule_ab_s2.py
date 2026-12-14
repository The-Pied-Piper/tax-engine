"""Schedule AB(S2) and AB428 line 42 and line 43 end to end (the worked return).

Alberta, 2025, the real manifest, salary $70,000 (line 43 without spouse figures is the line 39 of
26,692.23, as the line 43 and line 41 tests pin, line 40 and line 41 being 0). The spouse's figures
come from CRA 5009-s2-25e.txt: "Line 1 and line 59020: Enter the amount from line 58080 of their
Form AB428", line 2 "(maximum $1,719)", line 3 from line 58440, line 5 their line 26000 "if it is
$60,000 or less" else their line 8 or 15 "divided by 8%", lines 6 to 8 from lines 58040, 32 and
58560, and "Line 11: Line 4 minus line 10 (if negative, enter "0") Enter this amount on line 58640
of your Form AB428". Form AB428 "Line 43: Add lines 39 to 42."

Hand-derived. Line 4 = 3,000 + 1,719 + 2,000 = 6,719. Line 9 = 8,000 + 1,000 + 500 = 9,500.
Taxable income 12,000 gives line 5 = 12,000, line 10 = 12,000 - 9,500 = 2,500 and line 11 = 6,719 -
2,500 = 4,219, so line 42 = 4,219 and line 43 = 26,692.23 + 4,219 = 30,911.23. Taxable income 80,000
with line 8 or 15 of 7,300 gives line 5 = 7,300 / 0.08 = 91,250, line 10 = 81,750 and line 11 = 0
(6,719 - 81,750 is negative), so line 43 stays 26,692.23. The line parts are pinned in
`test_take_home_schedule_ab_s2_lines.py`.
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
from tax_engine.registrations import artifact_kinds

D = Decimal
S2 = "ca-ab/schedule_ab_s2_"
LINE_42 = "ca-ab/ab428_amounts_transferred_line_42"
LINE_43 = "ca-ab/ab428_credits_subtotal_line_43"
LINE_11 = S2 + "amounts_transferred_line_11"
LINE_43_AT_SALARY = D("26692.23")
SPOUSE = {
    "age_amount_line_1": "3000",
    "pension_income_amount_line_2": "1719",
    "disability_amount_line_3": "2000",
    "amount_line_6": "8000",
    "amount_line_7": "1000",
    "amount_line_8": "500",
}


def _sheets(**figures: str) -> dict[str, Worksheet]:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    given += [Artifact(kinds.kind(f"{S2}{name}_input"), D(v)) for name, v in figures.items()]
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    return {name: sheet for name, (sheet,) in worksheets.items()}


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def test_without_spouse_figures_line_42_is_0_and_line_43_is_unchanged() -> None:
    sheets = _sheets()

    assert _figure(sheets["ca-ab/schedule_ab_s2"], LINE_11) == D("0")
    assert _figure(sheets["ca-ab/ab428_credits"], LINE_42) == D("0")
    assert _figure(sheets["ca-ab/ab428_credits"], LINE_43) == LINE_43_AT_SALARY


@pytest.mark.parametrize(
    ("income", "tax", "line_11", "line_43"),
    [("12000", "0", "4219", "30911.23"), ("80000", "7300", "0", "26692.23")],
)
def test_line_11_goes_on_line_42_and_line_43_adds_it(
    income: str, tax: str, line_11: str, line_43: str
) -> None:
    sheets = _sheets(**SPOUSE, taxable_income_line_5=income, ab428_tax_line_5=tax)

    assert _figure(sheets["ca-ab/schedule_ab_s2"], LINE_11) == D(line_11)
    assert _figure(sheets["ca-ab/ab428_credits"], LINE_42) == D(line_11)
    assert _figure(sheets["ca-ab/ab428_credits"], LINE_43) == D(line_43)
