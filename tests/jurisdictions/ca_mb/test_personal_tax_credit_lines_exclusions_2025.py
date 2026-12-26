"""The 2025 `ca-mb/personal_tax_credit_lines_exclusions` dataset: who cannot claim the personal tax
credit lines 8 and 10 to 16 of Form MB479, checked against the Manitoba guide 5007-PC (2025).

The guide, "Individuals who do not qualify": "You cannot claim this credit if any of the following
applies: You were claimed as a dependant by anyone on their Form MB428 / You were confined to a
prison or a similar institution at the end of the year and you were there for six months or more
during the year / Your spouse or common-law partner is claiming a transfer of part or all of your
age amount or your disability amount on their Schedule MB(S2) / Another person is claiming a
transfer of part or all of your disability amount on line 58480 of their Form MB428".

The dataset holds six conditions, each on a count: the four answers in the guide's order (counts 1
to 4, equal to 1 for yes), the residency answer (count 5, equal to 1 for not a resident) and the
one claim per couple answer (count 6, equal to 1 for yes). The count is 0 when any applies and 1
when none does. It is a count, so nothing is rounded.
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
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/personal_tax_credit_lines_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt"

# Made up for this test and not registered: the six answers and the result.
ANSWERS = tuple(CountKind(f"ex/answer_{number}") for number in range(1, 7))
RESULT = CountKind("ex/not_excluded")


def test_2025_conditions_are_the_six_answers_and_give_0_when_any_applies() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "You were claimed as a dependant by anyone on their Form MB428",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),),
            ),
            Condition(
                "You were confined to a prison or a similar institution at the end of the year "
                "and you were there for six months or more during the year",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
            Condition(
                "Your spouse or common-law partner is claiming a transfer of part or all of your "
                "age amount or your disability amount on their Schedule MB(S2)",
                (ConditionPart((ConditionTest("count", 3, "equal_to", D(1), None),)),),
            ),
            Condition(
                "Another person is claiming a transfer of part or all of your disability amount "
                "on line 58480 of their Form MB428",
                (ConditionPart((ConditionTest("count", 4, "equal_to", D(1), None),)),),
            ),
            Condition(
                "You were not a resident of Manitoba at the end of the year",
                (ConditionPart((ConditionTest("count", 5, "equal_to", D(1), None),)),),
            ),
            Condition(
                "Your spouse or common-law partner is claiming this credit for both of you",
                (ConditionPart((ConditionTest("count", 6, "equal_to", D(1), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_2025_conditions_cite_the_guide_and_do_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("answers", "count"),
    [
        ((0, 0, 0, 0, 0, 0), 1),
        ((1, 0, 0, 0, 0, 0), 0),
        ((0, 1, 0, 0, 0, 0), 0),
        ((0, 0, 1, 0, 0, 0), 0),
        ((0, 0, 0, 1, 0, 0), 0),
        ((0, 0, 0, 0, 1, 0), 0),
        ((0, 0, 0, 0, 0, 1), 0),
    ],
)
def test_the_count_is_0_when_any_answer_is_yes(
    answers: tuple[int, int, int, int, int, int], count: int
) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, 2025, CONDITIONS), ANSWERS, (), RESULT)

    result = capability.compute(
        tuple(Artifact(kind, value) for kind, value in zip(ANSWERS, answers, strict=True))
    ).outputs

    assert result == (Artifact(RESULT, count),)
