"""The RRSP and FHSA savings in every jurisdiction's take-home answer, end to end.

Every one of the 13 manifests lists Schedule 7 line 4 ("Line 2 plus line 3", the contributions the
RRSP deduction reads) and Schedule 15 line 1 (the FHSA contributions in the tax year) as savings.
The take-home is the salary less the total deductions and less the savings. The savings are not in
the total deductions; the tax they save stays in the income tax, so only the income tax moves.

Hand-computed for Ontario, 2025, a $70,000 salary: with no contributions the income tax is
11,497.09 and the take-home 53,468.68. With 10,000 into an RRSP and 8,000 into an FHSA the income
tax falls to 6,586.09, the savings are 18,000.00 and the take-home is
70,000 - 11,620.32 (deductions) - 18,000.00 = 40,379.68.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home
from tax_engine.application.models.take_home import TakeHomeResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.jurisdiction_code import JurisdictionCode

D = Decimal
RRSP = "ca/rrsp_contributions_march_to_december"
FHSA = "ca/fhsa_contributions_in_2025"
CONTRIBUTIONS = {RRSP: D(10000), FHSA: D(8000)}
JURISDICTIONS = [
    "CA-AB",
    "CA-BC",
    "CA-MB",
    "CA-NB",
    "CA-NL",
    "CA-NS",
    "CA-NT",
    "CA-NU",
    "CA-ON",
    "CA-PE",
    "CA-QC",
    "CA-SK",
    "CA-YT",
]


def _answer(jurisdiction: str, year: int, inputs: dict[str, Decimal]) -> TakeHomeResult:
    request = TakeHomeRequest(JurisdictionCode(jurisdiction), year, D(70000), inputs=inputs)
    return build_take_home().compute(request)


def test_ontario_2025_takes_the_contributions_off_as_savings() -> None:
    blank = _answer("CA-ON", 2025, {})
    saved = _answer("CA-ON", 2025, CONTRIBUTIONS)

    assert (blank.income_tax, blank.total_savings, blank.take_home) == (
        D("11497.09"),
        D("0.00"),
        D("53468.68"),
    )
    assert (saved.income_tax, saved.total_deductions) == (D("6586.09"), D("11620.32"))
    assert (saved.total_savings, saved.take_home) == (D("18000.00"), D("40379.68"))


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("jurisdiction", JURISDICTIONS)
def test_every_jurisdiction_lists_both_savings_and_only_the_income_tax_moves(
    jurisdiction: str, year: int
) -> None:
    blank = _answer(jurisdiction, year, {})
    saved = _answer(jurisdiction, year, CONTRIBUTIONS)

    assert [(s.reference, s.amount) for s in blank.savings] == [("4", D(0)), ("1", D(0))]
    assert [(s.reference, s.amount) for s in saved.savings] == [("4", D(10000)), ("1", D(8000))]
    assert saved.total_savings == D(18000)
    assert saved.income_tax < blank.income_tax
    assert saved.total_deductions - saved.income_tax == blank.total_deductions - blank.income_tax
    assert saved.take_home == D(70000) - saved.total_deductions - saved.total_savings
    assert blank.take_home == D(70000) - blank.total_deductions
