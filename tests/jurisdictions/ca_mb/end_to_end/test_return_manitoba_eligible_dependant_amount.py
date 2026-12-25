"""The Manitoba amount for an eligible dependant (MB428 lines 14 to 16) end to end.

Manitoba, 2025, the real manifest. MB428 line 14 is the printed base 9,134.00, line 15 is the
dependant's net income (Schedule 5 line 30400 line 4, asked once) and line 16 is line 14 less
line 15, not below 0; the form prints no maximum. Line 18 adds it to lines 9, 10 and 13, and a
blank line 15 is no claim.

MB479 line 13 reads line 16: the printed claim 195.00 when line 16 is above 0 and line 9 is not
claimed, else 0.00, and line 17 adds it, so the dependant answer also claims the credit.

Hand-computed. Dependant net income 0 gives 9,134.00, 5,000 gives 4,134.00, and 9,134 or more gives
0.00. At $70,000 line 18 is 15,780.00 + 9,134.00 = 24,914.00, and the credit at 10.8% takes 986.47
(9,134.00 x 0.108 = 986.472) off the Manitoba tax, so line 57 rises from 2,176.12 to 3,162.59. The
same dependant answer also claims the federal eligible dependant amount (2,338.70 at this
salary), so total payable falls from 13,333.23 to 13,333.23 - 2,338.70 - 986.47 = 10,008.06. A
$300,000 salary has its basic personal amount cut to 7,974.74 at line 18, and the dependant amount
is not cut.

The rates. The amount is a printed figure, not a share of the filer's income, so it does not fall
as salary rises and the marginal rate is the one without a dependant at these salaries. A $100 raise
takes the marginal rate of itself (tax, CPP and EI), give or take the cent the tax is held to.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
MANITOBA = JurisdictionCode("CA-MB")
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


def _sheets(
    salary: str, dependant: str | None, year: int = 2025, **answers: int
) -> TaxCalculationResult:
    """`answers` are optional counts by catalog name (without the namespace prefix)."""
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        given.append(Artifact(kinds.kind(DEPENDANT), D(dependant)))
    for name, value in answers.items():
        kind = kinds.kind(f"ca-mb/{name}")
        given.append(Artifact(kind, kind.value_type(value)))
    return build_tax_computation().compute(TaxCalculationRequest(MANITOBA, year, tuple(given)))


@pytest.mark.parametrize(
    ("dependant", "line_16", "line_18", "line_57"),
    [
        ("0", "9134.00", "24914.00", "3162.59"),
        ("5000", "4134.00", "19914.00", "2622.59"),
        ("9134", "0.00", "15780.00", "2176.12"),
        ("10000", "0.00", "15780.00", "2176.12"),
    ],
)
def test_the_dependant_amount_reaches_line_18_and_the_manitoba_credits(
    dependant: str, line_16: str, line_18: str, line_57: str
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", dependant)
    (mb428,) = sheets["ca-mb/mb428_credits"]
    (part_2,) = sheets["ca-mb/mb428_credits_part_2"]

    assert mb428.get(kinds.kind("ca-mb/mb428_eligible_dependant_net_income_line_15")).value == D(
        dependant
    )
    assert mb428.get(kinds.kind("ca-mb/mb428_eligible_dependant_amount_line_16")).value == D(
        line_16
    )
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D(line_18)
    assert part_2.get(kinds.kind("ca-mb/mb428_non_refundable_credits_line_57")).value == D(line_57)


def test_a_filer_with_no_dependant_net_income_claims_nothing_and_nothing_else_moves() -> None:
    kinds = artifact_kinds()
    sheets = _sheets("70000", None)
    (mb428,) = sheets["ca-mb/mb428_credits"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert mb428.get(kinds.kind("ca-mb/mb428_eligible_dependant_amount_line_16")).is_blank
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D("15780.00")
    assert t1.get(kinds.kind("ca/total_payable")).value == D("13333.23")


@pytest.mark.parametrize(
    ("dependant", "line_13", "line_17"),
    [
        (None, "0.00", "195.00"),
        ("0", "195.00", "390.00"),
        ("9133", "195.00", "390.00"),
        ("9134", "0.00", "195.00"),
    ],
)
def test_the_dependant_amount_claims_the_mb479_credit_of_line_13(
    dependant: str | None, line_13: str, line_17: str
) -> None:
    kinds = artifact_kinds()
    (mb479,) = _sheets("70000", dependant)["ca-mb/mb479"]

    assert mb479.get(kinds.kind("ca-mb/mb479_eligible_dependant_credit_line_13")).value == D(
        line_13
    )
    assert mb479.get(kinds.kind("ca-mb/mb479_total_credits_line_17")).value == D(line_17)


def test_the_dependant_answer_lowers_the_total_payable_by_the_federal_and_manitoba_amounts() -> (
    None
):
    kinds = artifact_kinds()
    (t1,) = _sheets("70000", "0")["ca/t1_tax_and_credits"]

    assert t1.get(kinds.kind("ca/total_payable")).value == D("10008.06")


def test_the_dependant_amount_is_not_cut_at_300000() -> None:
    kinds = artifact_kinds()
    (mb428,) = _sheets("300000", "0")["ca-mb/mb428_credits"]

    assert mb428.get(kinds.kind("ca-mb/mb428_eligible_dependant_amount_line_16")).value == D(
        "9134.00"
    )
    assert mb428.get(kinds.kind("ca-mb/mb428_credits_subtotal_line_18")).value == D("17108.74")


@pytest.mark.parametrize("salary", ["30000", "70000", "150000"])
def test_the_marginal_rate_with_a_dependant_is_what_a_hundred_dollar_raise_takes(
    salary: str,
) -> None:
    inputs = {DEPENDANT: D("0")}
    low = build_take_home().compute(
        TakeHomeRequest(MANITOBA, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(MANITOBA, 2025, D(salary) + 100, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    raise_in_deductions = (high.salary - high.take_home) - (low.salary - low.take_home)
    assert abs(raise_in_deductions / 100 - low.marginal_tax_rate.value) <= D("0.0001")


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("answers", "line_13"),
    [
        ({}, "195.00"),
        ({"mb479_dependant_social_assistance_line_13": 0}, "195.00"),
        ({"mb479_dependant_social_assistance_line_13": 1}, "0.00"),
        ({"mb479_dependant_confined_line_13": 1}, "0.00"),
    ],
)
def test_a_dependant_on_social_assistance_or_confined_does_not_claim_the_line_13_credit(
    year: int, answers: dict[str, int], line_13: str
) -> None:
    kinds = artifact_kinds()
    (mb479,) = _sheets("70000", "0", year, **answers)["ca-mb/mb479"]

    assert mb479.get(kinds.kind("ca-mb/mb479_eligible_dependant_credit_line_13")).value == D(
        line_13
    )
