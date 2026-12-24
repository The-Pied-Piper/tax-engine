"""The condition of the amount for young children on NS428, PE428 and NU428 line 18 (2025, 2026).

Guides 5003-PC, 5002-PC and 5014-PC line 58230: only the person with the lower net income claims.
Each province's dataset is one condition: the filer's net income (amount 1) is more than the net
income compared with it (amount 2, the partner's, or the filer's own where there is no partner).
The count is 0 when the condition applies, else 1; nothing is rounded.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
TEXT = "The filer's net income is above the net income compared with it"
EXPECTED = ConditionList(
    0,
    (
        Condition(
            TEXT,
            (ConditionPart((ConditionTest("amount", 1, "more_than", None, 2),)),),
        ),
    ),
)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("province", ["ns", "pe", "nu"])
def test_the_dataset_refuses_the_claim_when_the_filers_net_income_is_above_the_partners(
    province: str, year: int
) -> None:
    data = SOURCE.get(f"ca-{province}/young_children_lower_net_income_conditions", year, CONDITIONS)

    assert data.values == EXPECTED
    assert data.values.count_when_none_applies == 1


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("province", ["ns", "pe", "nu"])
def test_the_partners_net_income_is_needed_with_a_partner_and_a_counted_child(
    province: str, year: int
) -> None:
    data = SOURCE.get(
        f"ca-{province}/young_children_partner_figure_needed_conditions", year, CONDITIONS
    )

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "Had a spouse or common-law partner and a child is counted for the amount for "
                "young children",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                    ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),
                ),
            ),
        ),
    )
