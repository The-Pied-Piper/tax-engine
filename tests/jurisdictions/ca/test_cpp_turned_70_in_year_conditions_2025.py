"""Schedule 8 (5000-S8) Part 2 line A condition f), 2025: turned 70 in the tax year.

Form text (CRA 5000-s8-25e.txt, Part 2 line A): "f) You turned 70 years of age in 2025 and did not
elect to stop paying CPP contributions. Enter the number of months in the year, up to and including
the month you turned 70 years of age, on line A". The dataset `ca/cpp_turned_70_in_year` has one
condition on the birth year: born in 1955 gives the count 1 (the condition applies), anything else
0. It is a count, so nothing is rounded.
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
FAMILY = "ca/cpp_turned_70_in_year_conditions"
YEAR = 2025
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-s8/5000-s8-25e.txt"

# Made up for this test and not registered: the year of birth and the count it gives.
BIRTH_YEAR = CountKind("ex/birth_year")
APPLIES = CountKind("ex/turned_in_year")


def test_the_condition_is_a_birth_year_of_1955_gives_1_and_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "You were born in 1955",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1955), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(("year", "count"), [(1954, 0), (1955, 1), (1956, 0)])
def test_the_count_by_birth_year(year: int, count: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, YEAR, CONDITIONS), (BIRTH_YEAR,), (), APPLIES)

    (output,) = capability.compute((Artifact(BIRTH_YEAR, year),)).outputs

    assert output.kind is APPLIES
    assert output.value == count
