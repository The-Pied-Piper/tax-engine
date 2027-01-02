"""The Quebec prescription drug insurance premium in the federal medical claim, end to end (2027
return, the real manifest): 5005-R line 111 (line 33099) counts the filer's and the spouse's
premiums, with nothing typed.

A partner with no income and a salary of 50,000. The 2027 maximum premium is 789.00 (provisional),
so line 111 is 789.00 + 789.00 = 1,578.00. Line 160 (line 45200, the refundable medical expense
supplement) is an amount the filer types for a Quebec resident, so the premium does not move it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
FORM = "ca-qc/t1_tax_and_credits"


def test_a_partner_with_no_income_gets_both_premiums_in_the_federal_medical_claim() -> None:
    kinds = artifact_kinds()
    given: tuple[Artifact[Any], ...] = (
        Artifact(EMPLOYMENT_INCOME, D("50000")),
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("0")),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D("0")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )
    result = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2027, given)
    )
    (sheet,) = result[FORM]

    def figure(identifier: str) -> str:
        return str(sheet.get(kinds.kind(identifier)).value)

    line_113 = D(figure("ca-qc/medical_threshold_line_113"))
    assert figure("ca-qc/medical_expenses_claimed_line_111") == "1578.00"
    assert D(figure("ca-qc/medical_expenses_over_threshold_line_114")) == max(
        D("1578.00") - line_113, D("0.00")
    )
    assert sheet.get(kinds.kind("ca-qc/refundable_medical_expense_supplement_line_160")).is_blank
