"""The FHSA deduction (Schedule 15 line 57, T1 line 20805) end to end.

Ontario, 2025, the real manifest. T1 line 37 and line 20805 is Schedule 15 line 57 ("Enter this
amount on line 20805 of your return"), and line 23300 adds lines 35 to 52. A blank FHSA
deduction is read as the most the form allows, so with no history the whole contribution is
deducted.

Hand-computed. A $70,000 salary has a net income of 70,000 - 665.00 (line 22215) = 69,335.00 and
total payable 11,497.09. With 5,000 contributed, line 20805 is 5,000.00, line 23300 is 5,665.00 and
net income is 64,335.00. The 5,000 is taxed at 20.5% federally (1,025.00) and at 9.15% in Ontario
(457.50), with the surtax and the health premium unchanged, so total payable is
11,497.09 - 1,482.50 = 10,014.59.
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
FHSA_CONTRIBUTIONS = "ca/fhsa_contributions_in_2025"
RRSP_CONTRIBUTIONS = "ca/rrsp_contributions_march_to_december"


def _sheets(contributions: str | None, rrsp: str | None = None) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    for name, amount in ((FHSA_CONTRIBUTIONS, contributions), (RRSP_CONTRIBUTIONS, rrsp)):
        if amount is not None:
            given.append(Artifact(kinds.kind(name), D(amount)))
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("contributions", "line_57", "line_23300", "net_income", "total_payable"),
    [
        ("5000", "5000.00", "5665.00", "64335.00", "10014.59"),
        (None, "0.00", "665.00", "69335.00", "11497.09"),
    ],
)
def test_the_deduction_reaches_line_23300_net_income_and_the_total_payable(
    contributions: str | None,
    line_57: str,
    line_23300: str,
    net_income: str,
    total_payable: str,
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(contributions)
    (schedule_15,) = sheets["ca/schedule_15"]
    (t1_income,) = sheets["ca/t1_taxable_income"]
    (t1_tax,) = sheets["ca/t1_tax_and_credits"]

    assert schedule_15.get(kinds.kind("ca/fhsa_deduction")).value == D(line_57)
    assert t1_income.get(kinds.kind("ca/fhsa_deduction_line_20805")).value == D(line_57)
    assert t1_income.get(kinds.kind("ca/deductions_from_total_income")).value == D(line_23300)
    assert t1_income.get(kinds.kind("ca/net_income")).value == D(net_income)
    assert t1_tax.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_the_fhsa_and_the_rrsp_deductions_are_both_added_into_line_23300() -> None:
    # 3,000 FHSA and 5,000 RRSP: line 23300 is 8,000.00 + 665.00, net income 61,335.00, and the
    # 8,000 is taxed at 29.65% (2,372.00) so total payable is 11,497.09 - 2,372.00 = 9,125.09.
    kinds = artifact_kinds()
    (t1_income,) = _sheets("3000", "5000")["ca/t1_taxable_income"]

    assert t1_income.get(kinds.kind("ca/deductions_from_total_income")).value == D("8665.00")
    assert t1_income.get(kinds.kind("ca/net_income")).value == D("61335.00")
