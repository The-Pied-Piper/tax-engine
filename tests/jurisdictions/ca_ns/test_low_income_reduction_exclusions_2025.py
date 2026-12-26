"""The 2025 `ca-ns/low_income_reduction_exclusions` dataset: who cannot claim the Nova Scotia
low-income tax reduction (NS428 lines 65 to 85), checked against the Nova Scotia guide 5003-PC.

The guide: "If you had a spouse or common-law partner on December 31, 2025, you and your spouse or
common-law partner need to decide who will claim the low-income tax reduction". The dataset holds
two conditions, each on a count: the filer's answer that the partner is claiming it (the first
count, equal to 1 for yes) and whether the filer can claim at all under the age, spouse and parent
conditions (the second count, equal to 0 for no). The count is 0 when either applies and 1 when
neither does; nothing is rounded.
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
FAMILY = "ca-ns/low_income_reduction_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5003-pc/5003-pc-25e.txt"

# Made up for this test and not registered: the answer, the can-claim count and the result.
ANSWER = CountKind("ex/answer")
PRISON = CountKind("ex/prison")
CAN_CLAIM = CountKind("ex/can_claim")
RESULT = CountKind("ex/not_excluded")


def test_2025_conditions_are_the_two_answers_and_no_claim_and_give_0_when_any_applies() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "Your spouse or common-law partner is claiming the low-income tax reduction",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),),
            ),
            Condition(
                "On December 31, 2025, you were confined to a prison or a similar institution "
                "for a total of more than six months during 2025",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
            Condition(
                "You cannot claim the low-income tax reduction under the age, spouse and parent "
                "conditions",
                (ConditionPart((ConditionTest("count", 3, "equal_to", D(0), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_2025_conditions_cite_the_guide_and_do_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("answer", "prison", "can_claim", "count"),
    [(0, 0, 1, 1), (1, 0, 1, 0), (0, 1, 1, 0), (0, 0, 0, 0), (1, 1, 0, 0)],
)
def test_the_count_is_0_when_the_partner_claims_the_filer_was_confined_or_cannot_claim(
    answer: int, prison: int, can_claim: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (ANSWER, PRISON, CAN_CLAIM), (), RESULT
    )

    result = capability.compute(
        (Artifact(ANSWER, answer), Artifact(PRISON, prison), Artifact(CAN_CLAIM, can_claim))
    ).outputs

    assert result == (Artifact(RESULT, count),)
