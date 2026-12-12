"""The Nova Scotia spouse or common-law partner amount (NS428 lines 11 to 13) end to end.

Nova Scotia, 2025, the real manifest. NS428 line 11 is the printed base 12,618.00, line 12 the more
of $874 and the partner's net income (Schedule 5 line 4, asked once) and line 13 is line 11 less
line 12, not below 0 and not over the printed maximum 11,744. Line 19 adds it to lines 9 and 10, and
a blank line 12 is no claim.

Hand-computed. Partner net income 0 gives line 12 of 874.00 and line 13 of 11,744.00; 5,000 gives
5,000 and 7,618.00; 20,000 is above the base and gives 0.00. At $70,000 line 19 is 11,744.00 +
11,744.00 = 23,488.00 for a partner of 0, and the credits at 8.79% take 11,744.00 x 8.79% = 1,032.30
off the Nova Scotia tax of 7,213.10, so line 99 is 6,180.80. The same partner answer also claims the
federal spouse amount (Schedule 5 line 5), so total payable falls from 14,798.74 to 11,427.74. A
$200,000 salary has the same Nova Scotia credit.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NOVA_SCOTIA = JurisdictionCode("CA-NS")
PARTNER = "ca/spouse_net_income_line_4"


def _sheets(salary: str, partner: str | None) -> TaxCalculationResult:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind(PARTNER), D(partner)))
    return build_tax_computation().compute(TaxCalculationRequest(NOVA_SCOTIA, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "partner", "line_12", "line_13", "line_19", "line_99", "total_payable"),
    [
        ("70000", "0", "874.00", "11744.00", "23488.00", "6180.80", "11427.74"),
        ("70000", "5000", "5000", "7618.00", "19362.00", "6543.47", "12515.41"),
        ("70000", "20000", "20000", "0.00", "11744.00", "7213.10", "14798.74"),
        ("200000", "0", "874.00", "11744.00", "23488.00", "30182.88", "67376.18"),
    ],
)
def test_the_partner_amount_reaches_line_19_and_the_nova_scotia_tax(
    salary: str,
    partner: str,
    line_12: str,
    line_13: str,
    line_19: str,
    line_99: str,
    total_payable: str,
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, partner)
    (ns428,) = sheets["ca-ns/ns428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert ns428.get(kinds.kind("ca-ns/ns428_spouse_income_line_12")).value == D(line_12)
    assert ns428.get(kinds.kind("ca-ns/ns428_spouse_amount_line_13")).value == D(line_13)
    assert ns428.get(kinds.kind("ca-ns/ns428_credits_subtotal_line_19")).value == D(line_19)
    assert ns428.get(kinds.kind("ca-ns/ns428_nova_scotia_tax_line_99")).value == D(line_99)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_filer_with_no_partner_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (ns428,) = sheets["ca-ns/ns428"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert ns428.get(kinds.kind("ca-ns/ns428_spouse_amount_line_13")).is_blank
    assert ns428.get(kinds.kind("ca-ns/ns428_credits_subtotal_line_19")).value == D("11744.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("14798.74")


@pytest.mark.parametrize("salary", ["110000", "150000", "220000"])
def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {PARTNER: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(NOVA_SCOTIA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(NOVA_SCOTIA, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    assert abs((high.income_tax - low.income_tax) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0001"
    )


@pytest.mark.parametrize("partner", ["10000.004", "10000.006"])
def test_a_partner_net_income_with_a_fraction_of_a_cent_is_refused(partner: str) -> None:
    with pytest.raises(SubCentAmountError, match="ca/spouse_net_income_line_4 must be in whole"):
        _sheets("70000", partner)


def test_a_partner_adds_the_300_reduction_to_the_low_income_reduction() -> None:
    """Hand-computed at a salary of 20,000: line 74 is 300.00 (line 71) plus 300.00 (line 72), so
    line 76 is 600.00; line 83 is 241.75, so line 84 is 600.00 less 241.75, 358.25, where the basic
    reduction alone gives 58.25."""
    kinds = artifact_kinds()
    (with_partner,) = _sheets("20000", "0")["ca-ns/ns428"]
    (alone,) = _sheets("20000", None)["ca-ns/ns428"]

    assert with_partner.get(kinds.kind("ca-ns/ns428_low_income_reduction_line_74")).value == D(
        "600.00"
    )
    assert with_partner.get(kinds.kind("ca-ns/ns428_low_income_reduction_line_84")).value == D(
        "358.25"
    )
    assert alone.get(kinds.kind("ca-ns/ns428_low_income_reduction_line_84")).value == D("58.25")
