"""AB428 (2025) line 40, the student loan interest, through the real engine from a salary.

Form text (Form AB428, CRA 5009-c-25e.txt): line 40 "Interest paid on your student loans (amount
from line 31900 of your return)", line 52 "Line 43 plus line 51 =", line 54 "Line 52 multiplied by
the percentage from line 53 =". T1 line 31900 is asked once as `ca/student_loan_interest`.

The hand figures are asserted (not a CRA example): at a $70,000 salary line 43 is 26,692.23 without
the interest, so with $500.00 it is 27,192.23, line 54 is 8% of it, 2,175.38 (2,135.38 without).
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ab import catalog as ab
from tax_engine.registrations import artifact_kinds

D = Decimal


def test_student_loan_interest_raises_the_alberta_credit_at_the_alberta_rate() -> None:
    kind = artifact_kinds().kind("ca/student_loan_interest")
    assert isinstance(kind, AmountKind)
    request = TaxCalculationRequest(
        JurisdictionCode("CA-AB"),
        2025,
        (Artifact(EMPLOYMENT_INCOME, D("70000")), Artifact(kind, D("500.00"))),
    )

    (sheet,) = build_tax_computation().compute(request)["ca-ab/ab428_credits"]

    assert sheet.get(ab.AB428_STUDENT_LOAN_INTEREST_LINE_40).value == D("500.00")
    assert sheet.get(ab.AB428_CREDITS_SUBTOTAL_LINE_43).value == D("27192.23")
    assert sheet.get(ab.AB428_CREDITS_AT_RATE_LINE_54).value == D("2175.38")
