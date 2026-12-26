"""The 2025 condition for the NU428 amount for an eligible dependant beside the spouse amount,
checked against CRA's guide 5014-PC text (line 58160).

Guide line 58160: the amount is claimed if the rules for line 30400 are met, which allows it only
when no amount was claimed on line 30300 (here line 13, line 58120). The dataset is one condition
read on line 13 (amount 1) and line 16 (amount 2). The count is 0 when both are above 0, else 1;
nothing is rounded. The minimum of 1 refuses a count of 0.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_nu.nu428_support import parameter_source

D = Decimal
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5014-pc/5014-pc-25e.txt"

# Made up for this test and not registered: the two amounts and the count they give.
SPOUSE = AmountKind("ex/spouse_amount")
DEPENDANT = AmountKind("ex/dependant_amount")
ALLOWED = CountKind("ex/allowed")


def test_2025_the_condition_is_an_amount_on_both_lines() -> None:
    data = parameter_source().get("ca-nu/eligible_dependant_claim_conditions", 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "an amount is claimed on line 13 and on line 16",
                (
                    ConditionPart((ConditionTest("amount", 1, "more_than", D("0"), None),)),
                    ConditionPart((ConditionTest("amount", 2, "more_than", D("0"), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("spouse", "dependant", "count"),
    [("2274", "5000", 0), ("0.01", "0.01", 0), ("0", "5000", 1), ("2274", "0", 1), ("0", "0", 1)],
)
def test_2025_the_count_is_0_only_when_both_amounts_are_above_0(
    spouse: str, dependant: str, count: int
) -> None:
    data = parameter_source().get("ca-nu/eligible_dependant_claim_conditions", 2025, CONDITIONS)
    capability = CountByConditions(data, (), (SPOUSE, DEPENDANT), ALLOWED)

    result = capability.compute((Artifact(SPOUSE, D(spouse)), Artifact(DEPENDANT, D(dependant))))

    assert result.outputs == (Artifact(ALLOWED, count),)


def test_2025_the_minimum_is_the_one_claim_allowed() -> None:
    data = parameter_source().get("ca-nu/eligible_dependant_claim_allowed_minimum", 2025, AMOUNT)

    assert data.values == Amount(D("1"))
    assert data.sources == (GUIDE,)
