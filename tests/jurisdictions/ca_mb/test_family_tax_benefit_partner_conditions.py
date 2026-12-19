"""The Schedule MB428-A line 5 and 6 conditions datasets (2025 and provisional 2026).

Guide 5007-PC, page 9: line 5 is claimed when the amount on line 1 of Schedule MB(S2) "is more than
the amount on line 11 of that schedule"; line 6 when the disability amount is claimed on line 3 of
the schedule "and the amount on line 12 is more than the amount on line 4 of that schedule".
Nothing is rounded; the count is 1 when the condition applies.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())

EXPECTED = {
    "ca-mb/family_tax_benefit_partner_age_amount_conditions": ConditionList(
        1,
        (
            Condition(
                "Age amount transferred on line 1 of Schedule MB(S2) is more than line 11 of "
                "that schedule",
                (ConditionPart((ConditionTest("amount", 1, "more_than", None, 2),)),),
            ),
        ),
    ),
    "ca-mb/family_tax_benefit_partner_disability_amount_conditions": ConditionList(
        1,
        (
            Condition(
                "Disability amount claimed on line 3 of Schedule MB(S2) and its line 12 is more "
                "than its line 4",
                (
                    ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),
                    ConditionPart((ConditionTest("amount", 2, "more_than", None, 3),)),
                ),
            ),
        ),
    ),
}


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("family", EXPECTED)
def test_the_condition_is_the_guide_comparison_and_nothing_is_rounded(
    year: int, family: str
) -> None:
    data = SOURCE.get(family, year, CONDITIONS)

    assert data.values == EXPECTED[family]
    assert data.values.count_when_none_applies == 0
    assert data.rounding == NO_ROUNDING
