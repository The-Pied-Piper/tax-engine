"""The `ca-bc/spouse_credit_exclusions` dataset (2025): the
conditions that bar the additional credit for a spouse or common-law partner (line 10) of Form BC479
on top of those of `ca-bc/sales_tax_credit_exclusions`, checked against the British Columbia Tax
Information for 2025 (CRA 5010-PC).

The guide's section "Sales tax credit": "If you are claiming the additional credit for your spouse
or common-law partner (line 10), your spouse or common-law partner must have been a resident of
British Columbia on December 31, 2025"; the guide prints no sentence barring a partner who died in
the year. The answers, in order: partner not a resident on December 31, then the count of
`ca-bc/sales_tax_credit_exclusions` (position 2, a count read as barred when it is 0), then the
partner incarcerated and the partner exempted from income tax, each with the adjusted family net
income (BC479 line 6) at $21,750 or more (the guide's partner bullet, which bars line 10 only). A
partner who was confined or exempt at the end of the year bars the sales tax credit, so it bars
this count too.

The count is 0 when any applies and 1 when none does. It is a count, so nothing is rounded.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/spouse_credit_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5010-pc/5010-pc-25e.txt"

# Made up for this test and not registered: the answers, the income and the count they give.
ANSWERS = tuple(CountKind(f"ex/answer_{number}") for number in range(1, 4 + 1))
INCOME = AmountKind("ex/income")
ALLOWED = CountKind("ex/allowed")


def _condition(text: str, position: int, than: int) -> Condition:
    return Condition(
        text, (ConditionPart((ConditionTest("count", position, "equal_to", D(than), None),)),)
    )


def _income_test(text: str, position: int) -> Condition:
    at_or_above = ConditionPart(
        (
            ConditionTest("amount", 1, "more_than", D(21750), None),
            ConditionTest("amount", 1, "equal_to", D(21750), None),
        )
    )
    return Condition(
        text,
        (ConditionPart((ConditionTest("count", position, "equal_to", D(1), None),)), at_or_above),
    )


def test_the_count_is_0_when_the_partner_is_not_a_resident_or_the_credit_is_barred() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            _condition(
                "Spouse or common-law partner not a resident of British Columbia on December 31",
                1,
                1,
            ),
            _condition(
                "Sales tax credit barred for you or your spouse or common-law partner", 2, 0
            ),
            _income_test(
                "Spouse or common-law partner incarcerated and adjusted family net income "
                "$21,750 or more",
                3,
            ),
            _income_test(
                "Spouse or common-law partner exempted from income tax and adjusted family net "
                "income $21,750 or more",
                4,
            ),
        ),
    )
    assert data.values.count_positions_read == frozenset({1, 2, 3, 4})
    assert data.values.amount_positions_read == frozenset({1})
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("not_resident", "sales_not_barred", "incarcerated", "exempted", "income", "count"),
    [
        (0, 1, 0, 0, "50000", 1),
        (1, 1, 0, 0, "0", 0),
        (0, 0, 0, 0, "0", 0),
        (0, 1, 1, 0, "20000", 1),
        (0, 1, 1, 0, "21749.99", 1),
        (0, 1, 1, 0, "21750", 0),
        (0, 1, 1, 0, "30000", 0),
        (0, 1, 0, 1, "20000", 1),
        (0, 1, 0, 1, "21750", 0),
    ],
)
def test_each_answer_bars_as_printed_and_all_clear_gives_1(
    not_resident: int,
    sales_not_barred: int,
    incarcerated: int,
    exempted: int,
    income: str,
    count: int,
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), ANSWERS, (INCOME,), ALLOWED
    )
    given = (
        *(
            Artifact(kind, value)
            for kind, value in zip(
                ANSWERS, (not_resident, sales_not_barred, incarcerated, exempted), strict=True
            )
        ),
        Artifact(INCOME, D(income)),
    )

    assert capability.compute(given).outputs == (Artifact(ALLOWED, count),)
