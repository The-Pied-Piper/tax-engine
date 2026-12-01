"""The Nunavut take-home return (2025) with the Northern residents deduction claimed: the full-year
resident living alone in their own dwelling, no trips and no special work site (the owner's
take-home assumption of 1 Dec 2026): Form T2222 line 1 and line 2 are 365 days each, given as the
inputs `ca/t2222_line_1_days` and `ca/t2222_line_2_days`, as any optional input is given.

T2222 (Zone A, all of Nunavut): line 1 and line 2 are each 365 x $11.00 = 4,015.00, line 3 their
sum 8,030.00, the deduction the lesser of that and 20% of the net income (T1 line 23600), entered
on T1 line 25500. Net income is the salary less the enhanced CPP of T1 line 22215 (and the second
additional of line 22200).

By hand: net income 19,835 / 29,735 / 69,335 / 198,926; 20% is 3,967.00 / 5,947.00 (below the
8,030.00 cap) and the cap 8,030.00 at the other two. Taxable income 15,868 / 23,788 / 61,305 /
190,896. At $70,000 Nunavut: 4% of 54,707 plus 7% of 6,598 = 2,650.14 less 4% of 23,643.23
(945.73) = 1,704.41; federal: 14.5% of 57,375 plus 20.5% of 3,930 = 9,125.025 less 14.5% of
21,969.23 (3,185.54) = 5,939.49. At $30,000: Nunavut 4% of 23,788 = 951.52 less 4% of 21,077.75
(843.11) = 108.41; federal 14.5% of 23,788 = 3,449.26 less 14.5% of 19,403.75 (2,813.54) = 635.72.
At $20,000 both taxes are 0 (the credits cover them). At $200,000 the basic personal amount is
tapered to 15,685.72 for the net income of 198,926: federal 8,319.375 + 11,761.875 + 16,414.32 +
3,774.06 = 40,269.63 less 14.5% of 21,590.30 = 37,139.04."""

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
T1 = "ca/t1_tax_and_credits"
NU428 = "ca-nu/nu428"
T2222 = "ca/t2222"
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"
LINE_19 = "ca/t2222_line_19"
NET_FEDERAL_TAX = "ca/net_federal_tax"
TOTAL_PAYABLE = "ca/total_payable"

# Salary, then T2222 line 19, NU428 line 66, net federal tax, total payable (T1 line 43500), CPP
# (base plus enhanced), CPP2, EI and the take-home (salary less total payable, CPP, CPP2 and EI).
CASES = [
    ("20000", "3967.00", "0.00", "0.00", "0.00", "981.75", "0", "328.00", "18690.25"),
    ("30000", "5947.00", "108.41", "635.72", "744.13", "1576.75", "0", "492.00", "27187.12"),
    ("70000", "8030.00", "1704.41", "5939.49", "7643.90", "3956.75", "0", "1077.48", "57321.87"),
    (
        "200000",
        "8030.00",
        "12728.25",
        "37139.04",
        "49867.29",
        "4034.10",
        "396.00",
        "1077.48",
        "144625.13",
    ),
]


def _figure(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    value: Any = sheet.get(kind).value
    assert isinstance(value, Decimal)
    return value


def _worksheets(salary: str) -> dict[str, tuple[Worksheet, ...]]:
    kinds = artifact_kinds()
    return build_tax_computation().compute(
        TaxCalculationRequest(
            NUNAVUT,
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(kinds.kind("ca/t2222_line_1_days"), 365),
                Artifact(kinds.kind("ca/t2222_line_2_days"), 365),
            ),
        )
    )


@pytest.mark.parametrize(
    (
        "salary",
        "line_19",
        "nunavut_tax",
        "federal_tax",
        "payable",
        "cpp",
        "cpp2",
        "ei",
        "take_home",
    ),
    CASES,
)
def test_the_return_with_the_northern_residents_deduction(
    salary: str,
    line_19: str,
    nunavut_tax: str,
    federal_tax: str,
    payable: str,
    cpp: str,
    cpp2: str,
    ei: str,
    take_home: str,
) -> None:
    worksheets = _worksheets(salary)
    (t1,) = worksheets[T1]
    (nu428,) = worksheets[NU428]
    (t2222,) = worksheets[T2222]

    assert _figure(t2222, LINE_19) == D(line_19)
    assert _figure(nu428, LINE_66) == D(nunavut_tax)
    assert _figure(t1, NET_FEDERAL_TAX) == D(federal_tax)
    assert _figure(t1, TOTAL_PAYABLE) == D(payable)
    assert D(payable) == D(federal_tax) + D(nunavut_tax)
    assert D(salary) - D(payable) - D(cpp) - D(cpp2) - D(ei) == D(take_home)
