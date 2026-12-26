"""The Ontario marginal tax rate when the net income is a loss, 2025, through the real engine.

Salary 20,000 and a social benefits repayment (T1 line 23500) of 30,000 make the net income (T1
line 23600) -10,165.00, which the T1 prints as 0. The marginal rate form totals the printed
line 23600 into `ca/marginal_net_income`; it must not refuse a loss. No tax is payable, so the
federal and Ontario parts are 0 and only the contributions are left: CPP 4.95% + 1% and EI 1.64%, 7.59%.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.deductions import SOCIAL_BENEFITS_REPAYMENT
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.kinds import bundled_kinds

D = Decimal


def test_a_net_income_loss_leaves_only_the_contribution_rate() -> None:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D("20000")),
                Artifact(SOCIAL_BENEFITS_REPAYMENT, D("30000")),
            ),
        )
    )
    kinds = bundled_kinds()

    assert worksheets["ca/take_home_marginal_rates"][0].get(
        kinds.kind("ca/marginal_net_income")
    ).value == D("0")
    assert worksheets["ca-on/return"][0].get(kinds.kind("ca-on/marginal_tax_rate")).value == D(
        "0.0759"
    )
