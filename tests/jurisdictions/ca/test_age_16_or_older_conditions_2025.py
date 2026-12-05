"""The 2025 conditions of the "aged 16 or older" count, checked against the Manitoba guide.

Manitoba guide 5007-PC (homeowners and renters affordability tax credits): "You were 16 years of
age or older at the end of the year". The dataset
`ca/age_16_or_older_conditions` has one condition on the year of birth (count 1), turned round
because conditions only test "more than": born after 2009 (under 16 on 31 December 2025) gives the
count 0, anything else 1.
It is a count, so nothing is rounded.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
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

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca/age_16_or_older_conditions"
YEAR = 2025
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",)

# Made up for this test and not registered: the year of birth and the count it gives.
BIRTH_YEAR = CountKind("ex/birth_year")
AGED_16 = CountKind("ex/aged_16_or_older")


def test_the_condition_is_a_birth_year_after_2009_and_gives_0() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "You were born after 2009",
                (ConditionPart((ConditionTest("count", 1, "more_than", D(2009), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_the_dataset_cites_the_guides_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.sources == SOURCES
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("year", "count"), [(1925, 1), (2009 - 1, 1), (2009, 1), (2009 + 1, 0), (2009 + 4, 0)]
)
def test_the_count_by_birth_year(year: int, count: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, YEAR, CONDITIONS), (BIRTH_YEAR,), (), AGED_16)

    (output,) = capability.compute((Artifact(BIRTH_YEAR, year),)).outputs

    assert output.kind is AGED_16
    assert output.value == count
