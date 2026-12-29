"""The RRSP deduction (Schedule 7 line 20, T1 line 20800) end to end.

Ontario, 2025, the real manifest. T1 line 36 and line 20800 is Schedule 7 line 20 ("Enter this
amount on line 20800 of your return"), and line 23300 adds lines 35 to 52. A blank deduction limit
(Schedule 7 line 11) is read as "the contributions fit", so the whole contribution is deducted.

Hand-computed. A $70,000 salary has a net income of 70,000 - 665.00 (line 22215) = 69,335.00 and
total payable 11,497.09. With 5,000 contributed from March to December, line 20800 is 5,000.00,
line 23300 is 5,665.00 and net income is 64,335.00. The 5,000 is taxed at 20.5% federally
(1,025.00) and at 9.15% in Ontario (457.50), with the surtax and the health premium unchanged, so
total payable is 11,497.09 - 1,482.50 = 10,014.59.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
CONTRIBUTIONS = "ca/rrsp_contributions_march_to_december"


def _sheets(contributions: str | None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if contributions is not None:
        given.append(Artifact(kinds.kind(CONTRIBUTIONS), D(contributions)))
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("contributions", "line_20", "line_23300", "net_income", "total_payable"),
    [
        ("5000", "5000.00", "5665.00", "64335.00", "10014.59"),
        (None, "0.00", "665.00", "69335.00", "11497.09"),
    ],
)
def test_the_deduction_reaches_line_23300_net_income_and_the_total_payable(
    contributions: str | None,
    line_20: str,
    line_23300: str,
    net_income: str,
    total_payable: str,
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(contributions)
    (schedule_7,) = sheets["ca/schedule_7"]
    (t1_income,) = sheets["ca/t1_taxable_income"]
    (t1_tax,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_7.get(kinds.kind("ca/rrsp_deduction")).value == D(line_20)
    assert t1_income.get(kinds.kind("ca/rrsp_deduction_line_20800")).value == D(line_20)
    assert t1_income.get(kinds.kind("ca/deductions_from_total_income")).value == D(line_23300)
    assert t1_income.get(kinds.kind("ca/net_income")).value == D(net_income)
    assert t1_tax.get(kinds.kind("ca/total_payable")).value == D(total_payable)
