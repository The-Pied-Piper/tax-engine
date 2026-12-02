"""The Northwest Territories take-home of a filer born in 1950, from the salary and the year of
birth alone: the real Northwest Territories manifest composed end to end.

The registered engine (`build_tax_computation`) runs the real manifest with the gross salary
(`ca/employment_income`) and the year of birth (`ca/birth_year`) as the only inputs. A filer born
in 1950 is over 65 for the year, so the age amount applies to NT428 (Worksheet NT428 "Line 58080 -
Age amount", NT428 line 10) and to the federal credits, and no CPP is paid (CPP stops at 70;
`ca/age_65_or_older` and the CPP age rule are tested with their lines). EI is still paid. The
take-home is the salary less income tax (T1 line 43500) and EI.

The 2025 figures at $20,000 and $30,000 are 0.00 income tax: the credits cover the tax. At $70,000
the figures are derived apart from the engine in
`test_the_70000_tax_follows_from_the_printed_figures` (net income 70,000; the Northern
residents deduction of T2222 is $8,030, taking the taxable income to 61,970): NT428 line 66 is
2,511.89 and the federal tax after credits 5,776.46, so T1 line
43500 is 8,288.35.

The 2026 figures use the provisional 2026 datasets and are pinned from the engine; the 2025
derivation above has the same structure.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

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
NT428 = "ca-nt/nt428"
LINE_66 = "ca-nt/nt428_northwest_territories_tax_line_66"
TOTAL_PAYABLE = ("ca/t1_tax_and_credits", "ca/total_payable")
EI = ("ca/t2204", "ca/t2204_line_16")
CPP_BASE = ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return")
CPP_ENHANCED = ("ca/schedule_8", "ca/cpp_part_3_line_12")
CPP2 = ("ca/schedule_8", "ca/cpp_part_3_line_22")
# Tax year, salary, NT428 line 66, T1 line 43500, EI, take-home.
CASES = [
    (2025, "20000", "0.00", "0.00", "328.00", "19672.00"),
    (2025, "30000", "0.00", "0.00", "492.00", "29508.00"),
    (2025, "70000", "2511.89", "8288.35", "1077.48", "60634.17"),
    (2026, "20000", "0.00", "0.00", "326.00", "19674.00"),
    (2026, "30000", "0.00", "0.00", "489.00", "29511.00"),
    (2026, "70000", "2441.76", "7876.78", "1123.07", "61000.15"),
]


def _worksheets(year: int, salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(
            NORTHWEST_TERRITORIES,
            year,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, 1950)),
        )
    )


def _figure(worksheets: dict[str, tuple[Worksheet, ...]], form: str, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return worksheets[form][0].get(kind).value


@pytest.mark.parametrize(("year", "salary", "line_66", "payable", "ei", "take_home"), CASES)
def test_the_born_1950_tax_ei_and_take_home_at_each_salary(
    year: int, salary: str, line_66: str, payable: str, ei: str, take_home: str
) -> None:
    worksheets = _worksheets(year, salary)

    assert _figure(worksheets, NT428, LINE_66) == D(line_66)
    assert _figure(worksheets, *TOTAL_PAYABLE) == D(payable)
    assert _figure(worksheets, *EI) == D(ei)
    assert _figure(worksheets, *CPP_BASE) == D("0.00")
    assert _figure(worksheets, *CPP_ENHANCED) == D("0.00")
    assert _figure(worksheets, *CPP2) == D("0.00")
    assert (D(salary) - _figure(worksheets, *TOTAL_PAYABLE) - _figure(worksheets, *EI)) == D(
        take_home
    )


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(D("0.01"), ROUND_HALF_UP)


def test_the_70000_tax_follows_from_the_printed_figures() -> None:
    # 2025. Net income 70,000 (no CPP), taxable income 61,970 after the T2222 deduction of 8,030.
    taxable = D("61970")
    net = D("70000")
    ei = D("1077.48")
    # The age amount: the printed maximum less 15% of the net income over 45,522 (both forms).
    nt_age = D("8727") - _cents((net - D("45522")) * D("0.15"))
    federal_age = D("9028") - _cents((net - D("45522")) * D("0.15"))
    # NT428: column 2 (over 51,964: 8.6% plus 3,065.88), credits at 5.9%.
    nt_before = _cents((taxable - D("51964")) * D("0.086") + D("3065.88"))
    nt_credits = _cents((D("17842") + nt_age + ei) * D("0.059"))
    nt_tax = nt_before - nt_credits
    # Federal: 14.5% to 57,375 and 20.5% over it, credits at 14.5% on the basic personal amount
    # 16,129, the age amount, EI and the Canada employment amount 1,471.
    before = _cents(D("57375") * D("0.145")) + _cents((taxable - D("57375")) * D("0.205"))
    credits = _cents((D("16129") + federal_age + ei + D("1471")) * D("0.145"))
    federal = before - credits

    assert nt_tax == D("2511.89")
    assert federal == D("5776.46")
    assert nt_tax + federal == D("8288.35")
