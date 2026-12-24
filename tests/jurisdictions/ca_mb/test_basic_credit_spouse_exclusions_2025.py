"""The 2025 `ca-mb/basic_credit_spouse_exclusions` dataset: when the spouse or common-law partner
credit of Form MB479 line 9 cannot be claimed, checked against the Manitoba guide 5007-PC (Personal
tax credit, 2025).

The guide: "You cannot claim the personal tax credit for a spouse or common-law partner who was
confined to a prison or a similar institution at the end of the year and was there for six months
or more during the year"; and "You and your spouse or common-law partner need to decide who will
claim this credit for both of you. Only one of you must claim this amount".

Three conditions, each on a count: the confined answer (count 1, equal to 1 for yes), the one claim
per couple answer (count 2, equal to 1 for yes) and whether the filer had a spouse or common-law
partner (count 3, equal to 0 for no). The count is 0 when any applies, else 1; nothing is rounded.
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
FAMILY = "ca-mb/basic_credit_spouse_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt"

# Made up for this test and not registered: the confined answer, the one claim per couple answer,
# the had-a-spouse count and the result.
CONFINED = CountKind("ex/confined")
CLAIMING = CountKind("ex/claiming")
SPOUSE = CountKind("ex/spouse")
RESULT = CountKind("ex/not_excluded")


def test_2025_conditions_are_the_two_answers_and_no_spouse_and_give_0_when_any_applies() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "Your spouse or common-law partner was confined to a prison or a similar "
                "institution at the end of the year and was there for six months or more during "
                "the year",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),),
            ),
            Condition(
                "Your spouse or common-law partner is claiming this credit for both of you",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
            Condition(
                "You did not have a spouse or common-law partner at the end of the year",
                (ConditionPart((ConditionTest("count", 3, "equal_to", D(0), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("confined", "claiming", "spouse", "count"),
    [(0, 0, 1, 1), (1, 0, 1, 0), (0, 1, 1, 0), (0, 0, 0, 0)],
)
def test_the_count_is_0_when_the_partner_was_confined_or_claims_or_there_is_no_partner(
    confined: int, claiming: int, spouse: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (CONFINED, CLAIMING, SPOUSE), (), RESULT
    )

    result = capability.compute(
        (Artifact(CONFINED, confined), Artifact(CLAIMING, claiming), Artifact(SPOUSE, spouse))
    ).outputs

    assert result == (Artifact(RESULT, count),)
