"""Form NU479 (2025, cost of living tax credit, lines 1 to 14) end to end over the real Nunavut
manifest: the credit reaches T1 lines 47900 and 167 and leaves the take-home alone.

The registered engine (`build_tax_computation`) runs with the gross salary the only input (T1
lines 24400, 25000 and 25600 left blank, read as 0, in all but the last test). The credit is
refundable and goes on T1 line 47900, after line 43500, so the take-home basis (salary less T1
line 43500, CPP, CPP2 and EI) does not change: the total payable (line 43500) of each salary below
is the figure the return gave before NU479 was built (20,000 and 70,000 are worked by hand in
`test_return_take_home.py`; the other two follow the same derivation) and is pinned here again.

Form text (Form NU479, CRA 5014-TC): "Line 8: Line 6 multiplied by the percentage from line 7
Basic credit (maximum $1,500)", "Line 7: Applicable rate 2%" and line 21 "Enter this amount on
line 47900 of your return". The built form ends at line 14 ("Line 14: Line 8 plus line 13 Total
cost of living tax credit"), which it exports and supplies for line 47900; with no custody
answers line 13 is 0.00 and line 14 is line 8. T1 line 166 adds line 47900 to the Canada workers
benefit (T1 line 45300, 1,621.00 at salary 20,000 and 0.00 above) and line 167 is line 148 minus
line 166, so it falls by the credit.

By hand, per salary (net income is the salary less the enhanced CPP deduction, line 23600):
- 20,000: net income 19,835.00, credit 2% = 396.70; line 166 = 1,621.00 + 396.70 = 2,017.70;
  line 167 = 0.00 - 2,017.70 = -2,017.70; take-home 20,000 - 0.00 - 981.75 - 0 - 328.00 = 18,690.25.
- 74,000: net income 73,214.00, credit 1,464.28 (below the maximum); line 167 = 8,698.73 -
  1,464.28 = 7,234.45; CPP 4,034.10, CPP2 4% of 2,700 = 108.00, EI 1,077.48; take-home
  74,000 - 8,698.73 - 4,034.10 - 108.00 - 1,077.48 = 60,081.69.
- 78,000: net income 77,054.00, 2% = 1,541.08 so the credit is 1,500.00; line 167 = 9,754.73 -
  1,500.00 = 8,254.73; CPP2 4% of 6,700 = 268.00; take-home 78,000 - 9,754.73 - 4,034.10 -
  268.00 - 1,077.48 = 62,865.69.
- 90,000: net income 88,926.00, 2% = 1,778.52 so the credit is 1,500.00; line 167 = 13,019.53 -
  1,500.00 = 11,519.53; CPP2 396.00; take-home 90,000 - 13,019.53 - 4,034.10 - 396.00 -
  1,077.48 = 71,472.89.
- Salary 30,000 with T1 lines 24400 of 1,000, 25000 of 735 and 25600 of 500: line 1 29,735.00,
  line 2 1,735.00, line 3 28,000.00, line 4 500.00, line 5 27,500.00, credit 550.00.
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
from tax_engine.registrations import artifact_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")
NU479 = "ca-nu/nu479"
T1 = "ca/t1_tax_and_credits"
REFUND = "ca/t1_refund_or_balance_owing"
RETURN = "ca-nu/return"
LINE_14 = "ca-nu/nu479_total_cost_of_living_credit_line_14"
LINE_47900 = "ca/provincial_credits_line_47900"
LINE_148 = "ca/total_payable"
LINE_166 = "ca/total_credits"
LINE_45300 = "ca/cwb_line_45300"
LINE_167 = "ca/refund_or_balance_owing"

# Salary, NU479 line 14 (line 8 with no custody answers), T1 line 148 (line 43500), line
# 166, line 167, CPP (base plus enhanced), CPP2, EI and the take-home (salary less line 148, CPP,
# CPP2 and EI).
CASES = [
    ("20000", "396.70", "0.00", "2017.70", "-2017.70", "981.75", "0", "328.00", "18690.25"),
    (
        "74000",
        "1464.28",
        "8698.73",
        "1464.28",
        "7234.45",
        "4034.10",
        "108.00",
        "1077.48",
        "60081.69",
    ),
    (
        "78000",
        "1500.00",
        "9754.73",
        "1500.00",
        "8254.73",
        "4034.10",
        "268.00",
        "1077.48",
        "62865.69",
    ),
    (
        "90000",
        "1500.00",
        "13019.53",
        "1500.00",
        "11519.53",
        "4034.10",
        "396.00",
        "1077.48",
        "71472.89",
    ),
]
PARAMS = ("salary", "credit", "payable", "line_166", "line_167", "cpp", "cpp2", "ei", "take_home")


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def _worksheets(salary: str, **lines: str) -> dict[str, tuple[Worksheet, ...]]:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    given += [
        Artifact(kinds.kind(f"ca/t1_line_{line}"), D(amount)) for line, amount in lines.items()
    ]
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))


@pytest.mark.parametrize(PARAMS, CASES)
def test_the_credit_is_on_t1_lines_47900_and_167_and_the_take_home_is_unchanged(
    salary: str,
    credit: str,
    payable: str,
    line_166: str,
    line_167: str,
    cpp: str,
    cpp2: str,
    ei: str,
    take_home: str,
) -> None:
    worksheets = _worksheets(salary)
    (nu479,) = worksheets[NU479]
    (t1,) = worksheets[T1]
    (summary,) = worksheets[RETURN]

    assert _figure(nu479, LINE_14) == D(credit)
    assert _figure(t1, LINE_47900) == D(credit)
    assert _figure(t1, LINE_148) == D(payable)
    assert _figure(worksheets[REFUND][0], LINE_166) == D(line_166)
    assert _figure(summary, LINE_167) == D(line_167)
    assert D(line_167) == D(payable) - D(line_166)
    assert D(salary) - D(payable) - D(cpp) - D(cpp2) - D(ei) == D(take_home)


def test_the_credit_is_capped_at_1500_above_an_adjusted_net_income_of_75000() -> None:
    below = _worksheets("74000")[NU479][0]
    above = _worksheets("78000")[NU479][0]

    assert D("73214.00") * D("0.02") == D("1464.28")
    assert D("77054.00") * D("0.02") == D("1541.08")
    assert _figure(below, LINE_14) == D("1464.28")
    assert _figure(above, LINE_14) == D("1500.00")


def test_t1_lines_24400_25000_and_25600_reach_the_credit() -> None:
    worksheets = _worksheets("30000", **{"24400": "1000", "25000": "735", "25600": "500"})
    (nu479,) = worksheets[NU479]
    (t1,) = worksheets[T1]

    assert _figure(nu479, "ca-nu/nu479_amounts_claimed_line_2") == D("1735.00")
    assert _figure(nu479, "ca-nu/nu479_adjusted_net_income_line_5") == D("27500.00")
    assert _figure(nu479, LINE_14) == D("550.00")
    assert _figure(t1, LINE_47900) == D("550.00")


def test_a_single_parent_adds_the_supplement_to_the_credit_on_t1_line_47900() -> None:
    # Salary 80,000: line 5 78,974.00, line 8 1,500.00 (2% is 1,579.48, capped), line 11 18,974.00,
    # 2% is 379.48 so line 13 is 255.12 and line 14 is 1,755.12. Custody answer yes, partner no.
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("80000")),
        Artifact(kinds.kind("ca-nu/nu479_custody_of_a_child"), 1),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 0),
    ]
    worksheets = build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(given)))
    (nu479,) = worksheets[NU479]
    (t1,) = worksheets[T1]

    assert _figure(nu479, LINE_14) == D("1755.12")
    assert _figure(t1, LINE_47900) == D("1755.12")
