"""The 2026 conditions of the Quebec "18 or older, or a spouse, or a child" count, against the
printed requirements.

Work premium, guide TP-1.G-V line 456 "Basic requirements", and solidarity tax credit, Schedule D
eligibility requirements. The dataset `ca-qc/age_18_or_older_conditions` has one condition on the
year of birth and the two answers (count 1), turned round because conditions only test "more
than": born after 2008, no spouse and not a parent gives the count 0, anything else 1. It is a
count, so nothing is rounded. The 2026 cutoff is provisional.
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

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/age_18_or_older_conditions"
YEAR = 2026
SOURCES = (
    "Revenu Quebec TP-1.G-V (2025-12), line 456, Basic requirements",
    "Revenu Quebec TP-1.D.D-V (2025-12), Schedule D, eligibility requirements",
)

# Made up for this test and not registered: the year of birth, the two answers and the count.
BIRTH_YEAR = CountKind("ex/birth_year")
SPOUSE = CountKind("ex/spouse")
PARENT = CountKind("ex/parent")
BORN = CountKind("ex/aged_18_or_older")


def test_the_condition_is_a_birth_year_after_2008_with_no_spouse_and_no_child_and_gives_0() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "Born after 2008, with no spouse and not a parent",
                (
                    ConditionPart((ConditionTest("count", 1, "more_than", D(2008), None),)),
                    ConditionPart((ConditionTest("count", 2, "equal_to", D(0), None),)),
                    ConditionPart((ConditionTest("count", 3, "equal_to", D(0), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_the_dataset_cites_the_form_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.sources == SOURCES
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("year", "spouse", "parent", "count"),
    [
        (2007, 0, 0, 1),
        (2008, 0, 0, 1),
        (2009, 0, 0, 0),
        (2009, 1, 0, 1),
        (2009, 0, 1, 1),
    ],
)
def test_the_count(year: int, spouse: int, parent: int, count: int) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, YEAR, CONDITIONS), (BIRTH_YEAR, SPOUSE, PARENT), (), BORN
    )

    (output,) = capability.compute(
        (Artifact(BIRTH_YEAR, year), Artifact(SPOUSE, spouse), Artifact(PARENT, parent))
    ).outputs

    assert output.kind is BORN
    assert output.value == count
