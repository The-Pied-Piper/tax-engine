"""Form NT479 (2025, cost of living tax credit, lines 1 to 21) end to end over the real Northwest
Territories manifest: the credit reaches T1 lines 47900 and 167 and leaves the take-home alone.

The registered engine (`build_tax_computation`) runs with the gross salary the only input in all
but the last two tests (T1 lines 24400, 25000 and 25600 blank, read as 0). The credit goes on T1
line 47900, after line 43500, so the take-home basis (salary less T1 line 43500, CPP, CPP2 and EI)
does not change: each salary's total payable (line 148) below is the figure the return gave before
NT479 was built (20,000 and 70,000 are worked by hand in `test_return_take_home.py`).

Form text (Form NT479, CRA 5012-TC): "Line 13 and line 62460: Enter the amount from line 12 or $942,
whichever applies. Basic credit for self (maximum $942)", "Line 20 and line 62490: Line 16 minus
line 19 (if negative, enter "0") Cost of living tax credit supplement =", "If you were under 18
years of age on December 31, 2025, enter "0" on line 20 and continue on line 21." and "Line 21 and
line 62510: Line 13 plus line 20 Enter this amount on line 47900 of your return. Northwest
Territories credit (maximum $942)". T1 line 166 adds line 47900 to the Canada workers benefit (T1
line 45300) and line 167 is line 148 minus line 166, so it falls by line 21.

By hand, per salary (net income is the salary less the enhanced CPP deduction, line 23600; the
ticket's table):
- 20,000: net income 19,835.00 in column 2, line 10 = 7,835.00 x 1.25% = 97.94, line 12 = 409.94,
  line 13 = 409.94, line 20 = 0.00 (350.00 less 409.94, not below 0), line 21 = 409.94; line 166 =
  1,633.00 + 409.94 = 2,042.94; line 148 = 0.00; line 167 = -2,042.94.
- 70,000: net income 69,335.00 in column 3, line 12 = 213.35 + 762.00 = 975.35, line 13 = 942.00,
  line 20 = 0.00, line 21 = 942.00; line 148 = 8,498.24; line 167 = 8,498.24 - 942.00 = 7,556.24.
- 10,000, born in 2010: line 13 = 260.00 (under 18: no CPP), line 20 = 0.00,
  line 21 = 260.00; born in 1990
  (or with no year) line 20 = 91.69 and line 21 = 350.00.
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
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.registrations import artifact_kinds

D = Decimal
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
NT479 = "ca-nt/nt479"
T1 = "ca/t1_tax_and_credits"
REFUND = "ca/t1_refund_or_balance_owing"
RETURN = "ca-nt/return"
LINE_13 = "ca-nt/nt479_basic_credit_line_13"
LINE_20 = "ca-nt/nt479_cost_of_living_supplement_line_20"
LINE_21 = "ca-nt/nt479_northwest_territories_credit_line_21"
LINE_47900 = "ca/provincial_credits_line_47900"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_167 = "ca/refund_or_balance_owing"

# Salary, NT479 line 13, line 20, line 21, T1 line 148 (line 43500), line 166 and line 167.
CASES = [
    ("20000", "409.94", "0.00", "409.94", "0.00", "2042.94", "-2042.94"),
    ("70000", "942.00", "0.00", "942.00", "8498.24", "942.00", "7556.24"),
]
PARAMS = ("salary", "line_13", "line_20", "line_21", "payable", "line_166", "line_167")


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(
    salary: str, birth_year: int | None = None, **lines: str
) -> dict[str, tuple[Worksheet, ...]]:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    given += [
        Artifact(kinds.kind(f"ca/t1_line_{line}"), D(amount)) for line, amount in lines.items()
    ]
    return build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, 2025, tuple(given))
    )


@pytest.mark.parametrize(PARAMS, CASES)
def test_the_credit_is_on_t1_lines_47900_and_167_and_the_take_home_is_unchanged(
    salary: str,
    line_13: str,
    line_20: str,
    line_21: str,
    payable: str,
    line_166: str,
    line_167: str,
) -> None:
    worksheets = _worksheets(salary)
    (nt479,) = worksheets[NT479]
    (t1,) = worksheets[T1]
    (summary,) = worksheets[RETURN]

    assert _figure(nt479, LINE_13) == D(line_13)
    assert _figure(nt479, LINE_20) == D(line_20)
    assert _figure(nt479, LINE_21) == D(line_21)
    assert _figure(t1, LINE_47900) == D(line_21)
    assert _figure(t1, LINE_148) == D(payable)
    assert _figure(worksheets[REFUND][0], LINE_166) == D(line_166)
    assert _figure(summary, LINE_167) == D(line_167)
    assert D(line_167) == D(payable) - D(line_166)


def test_the_credit_is_capped_at_942_from_an_adjusted_net_income_of_66000() -> None:
    # Column 3 reaches 942.00 at exactly 66,000 (762.00 + 18,000 x 1%).
    assert D("762.00") + (D("66000") - D("48000")) * D("0.01") == D("942.00")
    assert _figure(_worksheets("70000")[NT479][0], LINE_13) == D("942.00")


def test_a_filer_born_in_2010_has_no_supplement_and_the_basic_credit_alone() -> None:
    worksheets = _worksheets("10000", 2010)
    (nt479,) = worksheets[NT479]
    (t1,) = worksheets[T1]

    assert _figure(nt479, LINE_20) == D("0.00")
    assert _figure(nt479, LINE_21) == D("260.00")
    assert _figure(t1, LINE_47900) == D("260.00")


def test_a_filer_born_in_1990_has_the_supplement_up_to_350() -> None:
    (nt479,) = _worksheets("10000", 1990)[NT479]

    assert _figure(nt479, LINE_20) == D("91.69")
    assert _figure(nt479, LINE_21) == D("350.00")


def test_t1_lines_24400_25000_and_25600_reach_the_credit() -> None:
    # Line 5 is 29,735.00 - 1,735.00 - 500.00 = 27,500.00: column 2, 15,500.00 x 1.25% = 193.75,
    # line 12 = 505.75.
    worksheets = _worksheets("30000", None, **{"24400": "1000", "25000": "735", "25600": "500"})
    (nt479,) = worksheets[NT479]
    (t1,) = worksheets[T1]

    assert _figure(nt479, "ca-nt/nt479_adjusted_net_income_line_5") == D("27500.00")
    assert _figure(nt479, LINE_21) == D("505.75")
    assert _figure(t1, LINE_47900) == D("505.75")
