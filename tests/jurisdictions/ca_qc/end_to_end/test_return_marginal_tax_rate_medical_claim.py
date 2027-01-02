"""The Quebec marginal rate while TP-1 line 381 (Schedule B line 40) is above 0, worked by hand.

Line 40 is line 36 (the medical expenses, the filer's premium and the spouse's premium payable) less
3% of family income (line 37). A further dollar of salary adds N = 0.99 (the part of a dollar left
in line 275) to line 37 and so takes 3% x 0.99 = 0.0297 off the claim; while a premium is still
under its maximum it adds the Schedule K column rate (line 80) x N to line 36, for the filer and,
with a partner who has no income, for the spouse too, whether or not the filer pays the spouse's
premium on line 97. The claim is a credit at the line 389 rate of 20%, under the line 432 gate:

    rate = rate without the claim - 20% x (own premium slope + spouse premium slope - 0.0297)

- 2025, couple, $48,000: 0.390093007 - 20% x (2 x 0.058311 - 0.0297) = 0.372708607. With the choice
  to pay the spouse's premium: 0.448404007 - the same 0.0173844 = 0.431019607.
- 2025, couple, $51,000 (premiums at the maximum): 0.331782007 + 20% x 0.0297 = 0.337722007.
- 2026, couple, $48,500: 0.38640693 - 20% x (2 x 0.059994 - 0.0297) = 0.36834933; $51,500:
  0.32641293 + 0.00594 = 0.33235293.
- 2027, couple, $49,000: 0.38631862 - 0.0180576 = 0.36826102; $52,000: 0.32632462 + 0.00594 =
  0.33226462.
- Single filer with typed expenses: 2025, $25,000, premium still rising: 0.409398007 - 20% x
  (0.077616 - 0.0297) = 0.399814807; 2027, $25,000: 0.40621762 - 20% x (0.079893 - 0.0297) =
  0.39617902; 2026, $40,000, premium at the maximum: 0.32641293 + 0.00594 = 0.33235293.

Each rate is also checked against the change in the take-home deductions over a $100 raise, as in
`test_return_marginal_tax_rate_extra_run.py`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_qc.end_to_end.test_return_marginal_tax_rate_extra_run import (
    DEDUCTIONS,
    TOLERANCE,
)
from tests.kinds import bundled_kinds

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
STEP = 100

PARTNER_WITH_NO_INCOME: dict[str, Decimal | int] = {
    "ca/spouse_or_common_law_partner_on_december_31": 1,
    "ca/spouse_net_income_line_4": D(0),
    "ca-qc/spouse_net_income_line_275": D(0),
}
PAYS_SPOUSE_PREMIUM: dict[str, Decimal | int] = {
    **PARTNER_WITH_NO_INCOME,
    "ca-qc/schedule_k_pays_spouse_premium": 1,
}


def _expenses(amount: str) -> dict[str, Decimal | int]:
    return {"ca-qc/schedule_b_medical_expenses_line_36": D(amount)}


def _run(year: int, salary: int, given: dict[str, Decimal | int]) -> dict[str, Worksheet]:
    kinds = bundled_kinds()
    artifacts = (
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        *(Artifact(kinds.kind(name), value) for name, value in given.items()),
    )
    result = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, year, artifacts))
    return {form: sheet for form, (sheet,) in result.items()}


def _value(sheets: dict[str, Worksheet], form: str, name: str) -> Decimal:
    value = sheets[form].get(bundled_kinds().kind(name)).value
    assert isinstance(value, Decimal)
    return value


def _claim(sheets: dict[str, Worksheet]) -> Decimal:
    return _value(sheets, "ca-qc/schedule_b_part_c", "ca-qc/schedule_b_line_40")


def _deductions(sheets: dict[str, Worksheet]) -> Decimal:
    return sum((_value(sheets, form, name) for form, name in DEDUCTIONS), D("0"))


def _assert_rate(at: dict[str, Worksheet], raised: dict[str, Worksheet], rate: str) -> None:
    marginal = _value(at, "ca-qc/return", "ca-qc/marginal_tax_rate")
    assert marginal == D(rate)
    assert abs(marginal - (_deductions(raised) - _deductions(at)) / STEP) <= TOLERANCE


@pytest.mark.parametrize(
    ("year", "salary", "given", "claim_rises", "rate"),
    [
        (2025, 48_000, PARTNER_WITH_NO_INCOME, True, "0.3727"),
        (2025, 48_000, PAYS_SPOUSE_PREMIUM, True, "0.4310"),
        (2025, 51_000, PARTNER_WITH_NO_INCOME, False, "0.3377"),
        (2026, 48_500, PARTNER_WITH_NO_INCOME, True, "0.3683"),
        (2026, 51_500, PARTNER_WITH_NO_INCOME, False, "0.3324"),
        (2027, 49_000, PARTNER_WITH_NO_INCOME, True, "0.3683"),
        (2027, 52_000, PARTNER_WITH_NO_INCOME, False, "0.3323"),
        (2025, 25_000, _expenses("2000"), True, "0.3998"),
        (2026, 40_000, _expenses("5000"), False, "0.3324"),
        (2027, 25_000, _expenses("2000"), True, "0.3962"),
    ],
    ids=[
        "2025 couple rising",
        "2025 couple rising, pays the spouse's premium",
        "2025 couple falling",
        "2026 couple rising",
        "2026 couple falling",
        "2027 couple rising",
        "2027 couple falling",
        "2025 single rising",
        "2026 single falling",
        "2027 single rising",
    ],
)
def test_the_marginal_rate_counts_the_change_in_the_medical_claim(
    year: int, salary: int, given: dict[str, Decimal | int], claim_rises: bool, rate: str
) -> None:
    at = _run(year, salary, given)
    raised = _run(year, salary + STEP, given)

    assert _claim(at) > 0
    assert _claim(raised) > 0
    assert (_claim(raised) > _claim(at)) is claim_rises
    _assert_rate(at, raised, rate)


# The two cases where the term is absent.
@pytest.mark.parametrize(
    ("year", "salary", "given", "claimed", "rate"),
    [
        # Line 36 is under 3% of family income: line 40 is 0.
        (2027, 56_000, PARTNER_WITH_NO_INCOME, False, "0.3263"),
        # A claim, but no Quebec tax (line 432 is 0) for it to reduce.
        (2026, 10_000, _expenses("2000"), True, "0.0803"),
    ],
    ids=["line 40 is 0", "no Quebec tax"],
)
def test_the_marginal_rate_has_no_claim_term(
    year: int, salary: int, given: dict[str, Decimal | int], claimed: bool, rate: str
) -> None:
    at = _run(year, salary, given)
    raised = _run(year, salary + STEP, given)

    assert (_claim(at) > 0) is claimed
    _assert_rate(at, raised, rate)
