"""The 2025 `ca-qc/solidarity_lived_with_spouse_conditions` dataset: whether a blank Schedule D line
40 may be read as yes.

Schedule D (TP-1.D.D-V, 2025-12) line 12: "Did you live alone in a dwelling throughout 2025?" A
filer who answered yes and did not answer yes to line 40 gives 0, else 1. The counts are line 12
checked (first) and line 40 as typed, a blank read as 0 (second). A count, so nothing is rounded.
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
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/solidarity_lived_with_spouse_conditions"

# Made up for this test and not registered: the two answers and the count they give.
ALONE = CountKind("ex/lived_alone")
LIVED_WITH = CountKind("ex/lived_with")
POSSIBLE = CountKind("ex/possible")


def test_2025_condition_is_lived_alone_with_no_yes_on_line_40() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "Lived alone, with no yes on line 40",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", Decimal(1), None),)),
                    ConditionPart((ConditionTest("count", 2, "equal_to", Decimal(0), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_2025_condition_cites_the_schedule_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == ("Revenu Quebec TP-1.D.D-V (2025-12), Schedule D, Parts A and B",)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("alone", "lived_with", "count"), [(0, 0, 1), (0, 1, 1), (1, 0, 0), (1, 1, 1)]
)
def test_the_count_is_0_only_for_a_filer_alone_with_no_yes_on_line_40(
    alone: int, lived_with: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (ALONE, LIVED_WITH), (), POSSIBLE
    )

    result = capability.compute((Artifact(ALONE, alone), Artifact(LIVED_WITH, lived_with))).outputs

    assert result == (Artifact(POSSIBLE, count),)
