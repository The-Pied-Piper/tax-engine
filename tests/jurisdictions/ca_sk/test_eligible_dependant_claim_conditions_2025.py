"""The 2025 condition for SK428 line 16 beside line 13, checked against CRA's guide 5008-PC text
(lines 58160 and 58120).

The dataset is one condition, read on line 13 (amount 1) and line 16 (amount 2), each the amount
claimed, and on a partner lived with (counts 1 and 2). The count is 0 when both amounts are above
0, or when there was a partner lived with and line 16 is claimed, else 1; nothing is rounded.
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
from tests.jurisdictions.ca_sk.support import (
    saskatchewan_packages,
    saskatchewan_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(saskatchewan_packages().roots(), saskatchewan_parameter_parsers())
FAMILY = "ca-sk/eligible_dependant_claim_conditions"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5008-pc/5008-pc-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s5/5000-s5-25e.txt",
)

# Made up for this test and not registered: the two amounts and the count they give.
SPOUSE = AmountKind("ex/spouse_amount")
DEPENDANT = AmountKind("ex/dependant_amount")
PARTNER = CountKind("ex/partner")
LIVED_WITH = CountKind("ex/lived_with")
CLAIM = CountKind("ex/claim")


def test_2025_the_condition_is_an_amount_on_both_lines() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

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
            Condition(
                "had a partner, lived with, supported or was supported by them, and claims line 16",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D("1"), None),)),
                    ConditionPart((ConditionTest("count", 2, "equal_to", D("1"), None),)),
                    ConditionPart((ConditionTest("amount", 2, "more_than", D("0"), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == SOURCES
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("spouse", "dependant", "count"),
    [("0", "0", 1), ("0.01", "0", 1), ("0", "0.01", 1), ("0.01", "0.01", 0), ("19491", "19491", 0)],
)
def test_2025_the_count_is_0_only_when_both_amounts_are_claimed(
    spouse: str, dependant: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (PARTNER, LIVED_WITH), (SPOUSE, DEPENDANT), CLAIM
    )

    result = capability.compute(
        (
            Artifact(PARTNER, 0),
            Artifact(LIVED_WITH, 0),
            Artifact(SPOUSE, D(spouse)),
            Artifact(DEPENDANT, D(dependant)),
        )
    )

    assert result.outputs == (Artifact(CLAIM, count),)


@pytest.mark.parametrize(
    ("partner", "lived_with", "dependant", "count"),
    [(1, 1, "842", 0), (1, 1, "0", 1), (1, 0, "842", 1), (0, 1, "842", 1), (0, 0, "842", 1)],
)
def test_2025_the_count_is_0_for_a_partner_lived_with_and_a_line_16_amount(
    partner: int, lived_with: int, dependant: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (PARTNER, LIVED_WITH), (SPOUSE, DEPENDANT), CLAIM
    )

    result = capability.compute(
        (
            Artifact(PARTNER, partner),
            Artifact(LIVED_WITH, lived_with),
            Artifact(SPOUSE, D("0")),
            Artifact(DEPENDANT, D(dependant)),
        )
    )

    assert result.outputs == (Artifact(CLAIM, count),)
