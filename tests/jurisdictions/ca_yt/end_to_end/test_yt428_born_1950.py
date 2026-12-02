"""The Yukon take-home of a filer born in 1950, from the salary and the year of
birth alone: the real Yukon manifest composed end to end.

The registered engine (`build_tax_computation`) runs the real manifest with the gross salary
(`ca/employment_income`) and the year of birth (`ca/birth_year`) as the only inputs. A filer born
in 1950 is over 65 for the year, so the age amount applies to YT428 (line 10, a copy of T1 line
30100) and to the federal credits, and no CPP is paid (CPP stops at 70; `ca/age_65_or_older` and
the CPP age rule are tested with their lines). EI is still paid. The take-home is the salary less
income tax (T1 line 43500) and EI.

The 2025 figures at $20,000 and $30,000 are 0.00 income tax: the credits cover the tax. At $70,000
the figures are derived apart from the engine in
`test_the_70000_tax_follows_from_the_printed_figures` (net income 70,000; the Northern
residents deduction of T2222 is $8,030, taking the taxable income to 61,970): YT428 line 79 is
2,547.39 and the federal tax after credits 5,776.46, so T1 line 43500 is 8,323.85.

The 2026 figures use the provisional 2026 datasets and are pinned from the engine, and were
re-derived apart from it in the same way; the 2025 derivation above has the same structure.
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
YUKON = JurisdictionCode("CA-YT")
YT428 = "ca-yt/yt428"
LINE_79 = "ca-yt/yt428_yukon_tax_line_79"
TOTAL_PAYABLE = ("ca/t1_tax_and_credits", "ca/total_payable")
EI = ("ca/t2204", "ca/t2204_line_16")
CPP_BASE = ("ca/schedule_8", "ca/schedule_8_cpp_base_contributions_on_return")
CPP_ENHANCED = ("ca/schedule_8", "ca/cpp_part_3_line_12")
CPP2 = ("ca/schedule_8", "ca/cpp_part_3_line_22")
# Tax year, salary, YT428 line 79, T1 line 43500, EI, take-home.
CASES = [
    (2025, "20000", "0.00", "0.00", "328.00", "19672.00"),
    (2025, "30000", "0.00", "0.00", "492.00", "29508.00"),
    (2025, "70000", "2547.39", "8323.85", "1077.48", "60598.67"),
    (2026, "20000", "0.00", "0.00", "326.00", "19674.00"),
    (2026, "30000", "0.00", "0.00", "489.00", "29511.00"),
    (2026, "70000", "2471.77", "7906.79", "1123.07", "60970.14"),
]


def _worksheets(year: int, salary: str) -> dict[str, tuple[Worksheet, ...]]:
    return build_tax_computation().compute(
        TaxCalculationRequest(
            YUKON,
            year,
            (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(BIRTH_YEAR, 1950)),
        )
    )


def _figure(worksheets: dict[str, tuple[Worksheet, ...]], form: str, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return worksheets[form][0].get(kind).value


@pytest.mark.parametrize(("year", "salary", "line_79", "payable", "ei", "take_home"), CASES)
def test_the_born_1950_tax_ei_and_take_home_at_each_salary(
    year: int, salary: str, line_79: str, payable: str, ei: str, take_home: str
) -> None:
    worksheets = _worksheets(year, salary)

    assert _figure(worksheets, YT428, LINE_79) == D(line_79)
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
    age = D("9028") - _cents((net - D("45522")) * D("0.15"))
    # YT428: column 2 (over 57,375: 9% plus 3,672.00), credits at 6.4% on the basic personal
    # amount 16,129, the age amount, EI and the Canada employment amount 1,471.
    yukon_before = D("3672.00") + _cents((taxable - D("57375")) * D("0.09"))
    yukon_credits = _cents((D("16129") + age + ei + D("1471")) * D("0.064"))
    yukon_tax = yukon_before - yukon_credits
    # Federal: 14.5% to 57,375 (8,319.38 as printed) and 20.5% over it, credits at 14.5% on the
    # same amounts.
    before = D("8319.38") + _cents((taxable - D("57375")) * D("0.205"))
    credits = _cents((D("16129") + age + ei + D("1471")) * D("0.145"))
    federal = before - credits

    assert yukon_tax == D("2547.39")
    assert federal == D("5776.46")
    assert yukon_tax + federal == D("8323.85")
