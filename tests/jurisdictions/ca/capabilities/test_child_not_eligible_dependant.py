"""Unit tests for the ChildNotEligibleDependant capability (`ca/child_not_eligible_dependant`), with
made-up kinds.

Schedule 5 (CRA 5000-S5-25E) line 30400, block "Information about your dependant", asks the
"Year of birth" of the dependant; guide 5003-PC line 58230 (Nova Scotia) and the note of guide
5014-PC line 58230 (Nunavut) allow no young-children claim for a child "claimed ... as an eligible
dependant on line 58160". The year of birth cannot name the child, so the capability compares one
chart child's year of birth with the dependant's: 1 when they differ, or when the dependant's year
is blank (no dependant named), and 0 when they are the same.

Slots: consumed `year` (the child's year of birth, a count, never blank) and `dependant_year` (a
count, blank allowed), one produced `output` (a count, 1 or 0, so `core/times_count` can read it).
"""

from __future__ import annotations

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.blank import BLANK
from tax_engine.domain.capability import Capability
from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca.capabilities.child_not_eligible_dependant import (
    ChildNotEligibleDependant,
)
from tests.capabilities import bundled_capabilities

YEAR = CountKind("ex/child_birth_year")
DEPENDANT_YEAR = CountKind("ex/eligible_dependant_birth_year")
OUTPUT = CountKind("ex/child_not_eligible_dependant")


def counted(year: int, dependant_year: int | None) -> int:
    given = (
        Artifact(YEAR, year),
        Artifact(DEPENDANT_YEAR, BLANK if dependant_year is None else dependant_year),
    )
    (output,) = ChildNotEligibleDependant(YEAR, DEPENDANT_YEAR, OUTPUT).compute(given).outputs
    assert output.kind is OUTPUT
    assert type(output.value) is int
    return output.value


def test_is_registered_as_ca_child_not_eligible_dependant_and_declares_its_slots() -> None:
    assert (
        bundled_capabilities().get("ca/child_not_eligible_dependant") is ChildNotEligibleDependant
    )
    assert issubclass(ChildNotEligibleDependant, Capability)
    assert ChildNotEligibleDependant.PARAMETERS == {}
    assert ChildNotEligibleDependant.CONSUMES == {"year": int, "dependant_year": int}
    assert ChildNotEligibleDependant.PRODUCES == {"output": int}
    assert ChildNotEligibleDependant.BLANK_ALLOWED == frozenset({"dependant_year"})


@pytest.mark.parametrize(
    ("year", "dependant_year", "expected"),
    [
        (2022, 2019, 1),  # not the dependant's year: the child counts
        (2022, 2022, 0),  # the dependant's year: the child is the eligible dependant
        (2022, None, 1),  # no dependant named: the child counts
    ],
)
def test_one_unless_the_year_of_birth_is_the_dependants_else_zero(
    year: int, dependant_year: int | None, expected: int
) -> None:
    assert counted(year, dependant_year) == expected
