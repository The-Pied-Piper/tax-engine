"""The Ontario dependent children reduction (ON428 line 75, into lines 77 to 80) end to end.

Ontario, 2025, the real manifest. ON428 line 75 is the number of dependent children times $544,
line 77 adds it to line 74 (the basic 294.00), line 78 doubles line 77 and line 80, the Ontario tax
reduction, is line 78 less line 73 (not below 0). The reduction takes tax off, so it is claimed
only while line 73 is below the doubled line 77.

Hand-computed from the salary-only figures at a salary of 46,000, whose line 73 is 1,513.48, line
80 0.00 (line 78 is 588.00) and income tax 5,384.18: 1 child makes line 75 544.00, line 77 838.00,
line 78 1,676.00 and line 80 1,676.00 less 1,513.48, 162.52, so income tax falls by 162.52 to
5,221.66 (the LIFT credit, 221.25, stays below the 1,350.96 left on line 81); 2 children make line
77 1,382.00, line 78 2,764.00 and line 80 1,250.52, so income tax is 5,384.18 less 1,250.52,
4,133.66. At 30,000 line 73 is 766.81, so 1 child takes all of it (line 80 is 909.19, line 81 is
0) but the LIFT credit already took it, so income tax stays 1,798.04. Count blank is count 0.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
CHILDREN = "ca-on/on428_dependent_children_number_line_75"


@pytest.mark.parametrize(
    ("salary", "children", "line_75", "line_77", "line_80", "income_tax"),
    [
        ("46000", "0", "0.00", "294.00", "0.00", "5384.18"),
        ("46000", "1", "544.00", "838.00", "162.52", "5221.66"),
        ("46000", "2", "1088.00", "1382.00", "1250.52", "4133.66"),
        ("30000", "1", "544.00", "838.00", "909.19", "1798.04"),
    ],
)
def test_the_children_reduction_reaches_line_80_and_the_income_tax(
    salary: str, children: str, line_75: str, line_77: str, line_80: str, income_tax: str
) -> None:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(kinds.kind(CHILDREN), int(children)))
    sheets = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, given))
    (on428,) = sheets["ca-on/on428_tax"]
    answer = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), inputs={CHILDREN: int(children)})
    )

    assert on428.get(kinds.kind("ca-on/on428_dependent_children_reduction_line_75")).value == D(
        line_75
    )
    assert on428.get(kinds.kind("ca-on/on428_tax_reduction_line_77")).value == D(line_77)
    assert on428.get(kinds.kind("ca-on/on428_ontario_tax_reduction_line_80")).value == D(line_80)
    assert answer.income_tax == D(income_tax)


@pytest.mark.parametrize("salary", ["46000", "100000"])
def test_the_marginal_rate_with_children_is_what_a_hundred_dollar_raise_takes_off_the_take_home(
    salary: str,
) -> None:
    # Line 80 is above 0 at 46,000 with 2 children and 0 at 100,000.
    inputs = {CHILDREN: 2}
    low = build_take_home().compute(
        TakeHomeRequest(ONTARIO, 2025, D(salary), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(ONTARIO, 2025, D(salary) + 100, inputs=inputs))
    assert low.marginal_tax_rate is not None

    # Each take-home is rounded to the cent, so the hundred-dollar slope is good to 0.0002.

    assert abs(1 - (high.take_home - low.take_home) / 100 - low.marginal_tax_rate.value) <= D(
        "0.0002"
    )


def _line_75(partner: str | None, children: int = 2, salary: str = "46000") -> Decimal:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(kinds.kind(CHILDREN), children),
    ]
    if partner is not None:
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1))
    (on428,) = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))[
        "ca-on/on428_tax"
    ]
    return D(on428.get(kinds.kind("ca-on/on428_dependent_children_reduction_line_75")).value)


def _net_income(salary: str) -> Decimal:
    kinds = artifact_kinds()
    given = (Artifact(EMPLOYMENT_INCOME, D(salary)),)
    (on428,) = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, given))[
        "ca-on/on428_tax"
    ]
    return D(on428.get(kinds.kind("ca-on/on428_net_income_line_37")).value)


@pytest.mark.parametrize(
    ("partner", "line_75"),
    [
        (None, "1088.00"),  # no partner
        ("0", "1088.00"),  # the filer's is the higher
        (
            "-500",
            "1088.00",
        ),  # a partner's loss is a net income of 0 (line 23600), so the filer's is higher
        ("200000", "0.00"),  # the partner's is the higher: only they claim
    ],
)
def test_only_the_partner_with_the_higher_net_income_claims_line_75(
    partner: str | None, line_75: str
) -> None:
    assert _line_75(partner) == D(line_75)


@pytest.mark.parametrize(
    ("offset", "line_75"), [("-0.01", "1088.00"), ("0", "1088.00"), ("0.01", "0.00")]
)
def test_equal_net_incomes_claim_and_one_cent_above_does_not(offset: str, line_75: str) -> None:
    partner = _net_income("46000") + D(offset)

    assert _line_75(str(partner)) == D(line_75)


@pytest.mark.parametrize("children", [0, 1])
def test_a_partner_without_a_net_income_is_refused_whatever_the_children(children: int) -> None:
    kinds = artifact_kinds()

    given = (
        Artifact(EMPLOYMENT_INCOME, D("46000")),
        Artifact(kinds.kind(CHILDREN), children),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )
    with pytest.raises(BlankNotAllowedError, match="'spouse_net_income_line_4' was left blank"):
        build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, given))


def test_no_children_is_0_whatever_the_partner_earns() -> None:
    assert _line_75("200000", children=0) == D("0.00")
    assert _line_75(None, children=0) == D("0.00")
