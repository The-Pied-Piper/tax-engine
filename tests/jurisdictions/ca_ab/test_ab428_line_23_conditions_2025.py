"""The 2025 `ca-ab/ab428_line_23_conditions` dataset, Form AB428 (5009-C) line 23.

Guide 5009-PC line 58160 ("the rules are met for claiming the amount on line 30400") and Schedule 5
line 30400 ("If you did not claim an amount on line 30300 of your return, you may be able to claim
the amount for one eligible dependant"). The count is 0 when an amount is claimed on line 20
(position 1) and on line 23 (position 2), or when there was a partner lived with and line 23 is
claimed, else 1. A count, so nothing is rounded."""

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
from tests.jurisdictions.ca_ab.support import (
    alberta_packages,
    alberta_parameter_parsers,
    alberta_units,
)

SOURCE = YamlParameterSource(
    alberta_packages().roots(),
    alberta_parameter_parsers(),
    alberta_units(),
)
FAMILY = "ca-ab/ab428_line_23_conditions"
YEAR = 2025

# Made up for this test and not registered.
LINE_20 = AmountKind("ex/line_20")
LINE_23 = AmountKind("ex/line_23")
PARTNER = CountKind("ex/partner")
LIVED_WITH = CountKind("ex/lived_with")
RESULT = CountKind("ex/claim_allowed")


def test_the_conditions_give_0_for_both_amounts_or_a_partner_lived_with_and_line_16() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "an amount is claimed on line 20 and on line 23",
                (
                    ConditionPart((ConditionTest("amount", 1, "more_than", Decimal(0), None),)),
                    ConditionPart((ConditionTest("amount", 2, "more_than", Decimal(0), None),)),
                ),
            ),
            Condition(
                "had a partner, lived with, supported or was supported by them, and claims line 23",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", Decimal(1), None),)),
                    ConditionPart((ConditionTest("count", 2, "equal_to", Decimal(1), None),)),
                    ConditionPart((ConditionTest("amount", 2, "more_than", Decimal(0), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_the_dataset_cites_the_guide_and_schedule_5_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s5/5000-s5-25e.txt",
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5009-pc/5009-pc-25e.txt",
    )
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("line_13", "line_16", "count"),
    [("0", "0", 1), ("5323", "0", 1), ("0", "5323", 1), ("5323", "5323", 0)],
)
def test_the_count_is_0_only_when_both_amounts_are_claimed(
    line_13: str, line_16: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, YEAR, CONDITIONS), (PARTNER, LIVED_WITH), (LINE_20, LINE_23), RESULT
    )

    (output,) = capability.compute(
        (
            Artifact(PARTNER, 0),
            Artifact(LIVED_WITH, 0),
            Artifact(LINE_20, Decimal(line_13)),
            Artifact(LINE_23, Decimal(line_16)),
        )
    ).outputs

    assert output.value == count


@pytest.mark.parametrize(
    ("partner", "lived_with", "line_16", "count"),
    [(1, 1, "5323", 0), (1, 1, "0", 1), (1, 0, "5323", 1), (0, 1, "5323", 1), (0, 0, "5323", 1)],
)
def test_the_count_is_0_for_a_partner_lived_with_and_a_line_16_amount(
    partner: int, lived_with: int, line_16: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, YEAR, CONDITIONS),
        (PARTNER, LIVED_WITH),
        (LINE_20, LINE_23),
        RESULT,
    )

    (output,) = capability.compute(
        (
            Artifact(PARTNER, partner),
            Artifact(LIVED_WITH, lived_with),
            Artifact(LINE_20, Decimal(0)),
            Artifact(LINE_23, Decimal(line_16)),
        )
    ).outputs

    assert output.value == count
