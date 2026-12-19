"""The Ontario LIFT credit with a partner (Schedule ON428-A Part B), end to end.

Ontario, 2025, the real manifest. Schedule ON428-A (CRA 5006-A-25E): "If you had a spouse or
common-law partner at the end of the year, complete Part B". Part B line 35 adds the filer's
adjusted net income (line 13, copied as line 30 and line 33) and the partner's (line 28); line 37 is
line 35 less 65,000.00; line 38 is the more of line 32 (line 30 less 32,500.00) and line 37; line
40 is 5% of it; line 41 is the 875.00 maximum less line 40, not below 0, and ON428 line 85 reads it.

Hand-computed at a $30,000 salary, whose line 13 is 29,735.00 (net income after the 265.00 enhanced
CPP deduction), so line 32 is 0.00. A partner net income of 30,000 gives line 35 59,735.00, under
65,000.00, so the credit is the whole 875.00 and line 90 is the 300.00 health premium alone; 40,000
gives line 37 4,735.00, line 40 236.75 and a credit of 638.25, so line 90 is 766.81 less 638.25 plus
300.00, 428.56; 60,000 gives line 37 24,735.00, line 40 1,236.75 and no credit, so line 90 is
766.81 plus 300.00, 1,066.81. The Ontario tax before the credit (line 83) is 766.81: 5.05% of the
29,735.00 taxable income is 1,501.62, less 5.05% of the basic personal amount 12,747.00 (643.72) and
of the CPP base and EI of 1,803.75 (91.09).

The rates. With a partner the phase-out still takes 5% of each dollar of the filer's net income
(line 39 "Applicable rate 5%"), whichever of line 32 and line 37 is the more, so a raise takes
the marginal rate of itself.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_on.catalog import (
    LIFT_ADJUSTED_FAMILY_NET_INCOME_LINE_35,
    LIFT_ADJUSTED_NET_INCOME,
    LIFT_CREDIT,
    LIFT_CREDIT_FAMILY,
    LIFT_CREDIT_SINGLE,
    LIFT_FAMILY_EXCESS_OVER_FAMILY_THRESHOLD_LINE_37,
    LIFT_FAMILY_LARGER_EXCESS_LINE_38,
    LIFT_FAMILY_REDUCTION_LINE_40,
    LIFT_INCOME_AND_REPAYMENTS_LINE_9,
    LIFT_NET_INCOME,
    LIFT_SPOUSE_ADJUSTED_NET_INCOME_LINE_28,
    LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24,
    LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27,
    LIFT_UCCB_RDSP_INCOME_LINE_12,
    ON428_ONTARIO_TAX_LINE_90,
)
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
PARTNER = "ca/spouse_net_income_line_4"
HAS_PARTNER = "ca/spouse_or_common_law_partner_on_december_31"


def _sheets(
    salary: str, partner: str | None, answer: int = 1, more: dict[str, str] | None = None
) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(kinds.kind(PARTNER), D(partner)))
    given.append(Artifact(kinds.kind(HAS_PARTNER), answer))
    given.extend(Artifact(kinds.kind(name), D(amount)) for name, amount in (more or {}).items())
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


def _lines(sheets: TaxCalculationResult, *kinds: AmountKind) -> list[Decimal]:
    (lift,) = sheets["ca-on/on428_a"]
    return [lift.get(kind).value for kind in kinds]


def _line_90(sheets: TaxCalculationResult) -> Decimal:
    (on428_tax,) = sheets["ca-on/on428_tax"]
    return on428_tax.get(ON428_ONTARIO_TAX_LINE_90).value


@pytest.mark.parametrize(
    ("partner", "line_35", "line_37", "line_40", "credit", "line_90"),
    [
        ("30000", "59735.00", "0.00", "0.00", "875.00", "300.00"),
        ("40000", "69735.00", "4735.00", "236.75", "638.25", "428.56"),
        ("60000", "89735.00", "24735.00", "1236.75", "0.00", "1066.81"),
    ],
)
def test_the_partner_income_reduces_the_credit_through_part_b(
    partner: str, line_35: str, line_37: str, line_40: str, credit: str, line_90: str
) -> None:
    sheets = _sheets("30000", partner)

    assert _lines(
        sheets,
        LIFT_ADJUSTED_FAMILY_NET_INCOME_LINE_35,
        LIFT_FAMILY_EXCESS_OVER_FAMILY_THRESHOLD_LINE_37,
        LIFT_FAMILY_REDUCTION_LINE_40,
        LIFT_CREDIT_FAMILY,
        LIFT_CREDIT,
    ) == [D(line_35), D(line_37), D(line_40), D(credit), D(credit)]
    assert _line_90(sheets) == D(line_90)


def test_part_b_takes_the_more_of_line_32_and_line_37() -> None:
    # A $50,000 salary: line 13 is 49,535.00, line 32 is 17,035.00 and line 37 is 14,535.00 with a
    # partner of 30,000, so line 38 is line 32; with a partner of 40,000 line 37 is 24,535.00.
    smaller = _lines(_sheets("50000", "30000"), LIFT_FAMILY_LARGER_EXCESS_LINE_38)
    larger = _lines(_sheets("50000", "40000"), LIFT_FAMILY_LARGER_EXCESS_LINE_38)

    assert smaller == [D("17035.00")]
    assert larger == [D("24535.00")]


def test_without_a_partner_the_credit_is_part_a_line_20() -> None:
    # A partner net income given with the answer no is not on the form: line 20 is the credit.
    sheets = _sheets("30000", "60000", answer=0)

    assert _lines(sheets, LIFT_CREDIT, LIFT_CREDIT_SINGLE) == [D("875.00"), D("875.00")]
    assert _line_90(sheets) == D("300.00")


def test_a_partner_with_no_net_income_given_counts_as_no_income() -> None:
    sheets = _sheets("30000", None)

    assert _lines(sheets, LIFT_SPOUSE_ADJUSTED_NET_INCOME_LINE_28, LIFT_CREDIT) == [
        D("0.00"),
        D("875.00"),
    ]


def test_the_partner_uccb_and_rdsp_lines_come_off_the_partner_net_income() -> None:
    # Line 24 is 60,000 + 5,000 + 1,000, line 27 is 25,000 + 1,000, so line 28 is 40,000.00 (not
    # 60,000), and line 35 is 69,735.00 as with a partner net income of 40,000.
    sheets = _sheets(
        "30000",
        "60000",
        more={
            "ca-on/lift_spouse_uccb_repayment_line_22": "5000",
            "ca-on/lift_spouse_rdsp_repayment_line_23": "1000",
            "ca-on/lift_spouse_uccb_income_line_25": "25000",
            "ca-on/lift_spouse_rdsp_income_line_26": "1000",
        },
    )

    assert _lines(
        sheets,
        LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24,
        LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27,
        LIFT_SPOUSE_ADJUSTED_NET_INCOME_LINE_28,
        LIFT_CREDIT,
    ) == [D("66000.00"), D("26000.00"), D("40000.00"), D("638.25")]


def test_the_filer_uccb_and_rdsp_lines_make_line_13_the_income_before_them() -> None:
    # UCCB income 2,000 and RDSP income 3,000 are in net income and the repayments 1,000 and 500 are
    # taken off it, so line 6 is 33,235.00. Line 9 adds the repayments back (34,735.00) and line 12
    # is the 5,000 of income, so line 13 is the 29,735.00 of the salary alone.
    sheets = _sheets(
        "30000",
        None,
        more={
            "ca/uccb_income": "2000",
            "ca/rdsp_income": "3000",
            "ca/uccb_repayment": "1000",
            "ca/rdsp_income_repayment": "500",
        },
    )

    assert _lines(
        sheets,
        LIFT_NET_INCOME,
        LIFT_INCOME_AND_REPAYMENTS_LINE_9,
        LIFT_UCCB_RDSP_INCOME_LINE_12,
        LIFT_ADJUSTED_NET_INCOME,
    ) == [D("33235.00"), D("34735.00"), D("5000.00"), D("29735.00")]


@pytest.mark.parametrize(
    ("salary", "partner", "raise_by"),
    [
        # Line 32 is the more (17,035.00 against 14,535.00).
        ("50000", "30000", 100),
        # Line 37 is the more (9,685.00 against 2,185.00), and a larger raise keeps the cents the
        # tax is held to under 0.0001 of it.
        ("35000", "40000", 1000),
    ],
)
def test_the_marginal_rate_with_a_partner_is_what_a_raise_takes(
    salary: str, partner: str, raise_by: int
) -> None:
    inputs: dict[str, Decimal | int] = {PARTNER: D(partner), HAS_PARTNER: 1}
    low = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary) + raise_by, inputs=inputs)
    )
    assert low.marginal_tax_rate is not None

    taken = (high.total_deductions - low.total_deductions) / raise_by
    assert abs(taken - low.marginal_tax_rate.value) <= D("0.0001")
