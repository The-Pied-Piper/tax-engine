"""The 2025 `ca-ns/low_income_reduction_conditions` dataset: who can claim the Nova Scotia
low-income tax reduction (NS428 lines 65 to 85), checked against the Nova Scotia guide 5003-PC.

The guide: "You can claim the Nova Scotia low-income tax reduction if you were a resident of Nova
Scotia on December 31, 2025, and any of the following conditions applied to you: You were 19 years
of age or older / You had a spouse or common-law partner / You were a parent". The T1's aged-19 flag
counts the spouse and parent answers, so the one condition reads that flag (the first count). The
count is 1 when it applies and 0 when it does not; nothing is rounded.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_ns.support import nova_scotia_packages, nova_scotia_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(nova_scotia_packages().roots(), nova_scotia_parameter_parsers())
FAMILY = "ca-ns/low_income_reduction_conditions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5003-pc/5003-pc-25e.txt"

# Made up for this test and not registered: the flag and the count it gives.
AGE_19 = CountKind("ex/age_19_or_older")
CAN_CLAIM = CountKind("ex/can_claim")


def test_2025_conditions_are_the_age_19_flag_and_count_1_when_it_applies() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "You were 19 or older, had a spouse or partner, or were a parent",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0


def test_2025_conditions_cite_the_guide_and_do_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(("age_19", "count"), [(1, 1), (0, 0)])
def test_the_count_is_the_flag(age_19: int, count: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, 2025, CONDITIONS), (AGE_19,), (), CAN_CLAIM)

    result = capability.compute((Artifact(AGE_19, age_19),)).outputs

    assert result == (Artifact(CAN_CLAIM, count),)
