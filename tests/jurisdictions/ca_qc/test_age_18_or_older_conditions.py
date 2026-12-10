"""The Quebec "18 or older, or a spouse, or a child" count of the work premium (guide TP-1.G-V line
456) and the solidarity tax credit (Schedule D), 2025 and 2026. One condition: born after the
cutoff year (2007 for 2025, 2008 for 2026, provisional), no spouse and not a parent gives 0.
"""

from __future__ import annotations

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/age_18_or_older_conditions"

# Made up for this test and not registered.
YEAR_OF_BIRTH = CountKind("ex/birth_year")
SPOUSE = CountKind("ex/spouse")
PARENT = CountKind("ex/parent")
FLAG = CountKind("ex/age_18_or_older")


def _flag(tax_year: int, birth_year: int, spouse: int, parent: int) -> int:
    capability = CountByConditions(
        SOURCE.get(FAMILY, tax_year, CONDITIONS), (YEAR_OF_BIRTH, SPOUSE, PARENT), (), FLAG
    )
    inputs = (
        Artifact(YEAR_OF_BIRTH, birth_year),
        Artifact(SPOUSE, spouse),
        Artifact(PARENT, parent),
    )
    (output,) = capability.compute(inputs).outputs
    return int(output.value)


@pytest.mark.parametrize(
    ("tax_year", "birth_year", "spouse", "parent", "count"),
    [
        (2025, 2007, 0, 0, 1),
        (2025, 2008, 0, 0, 0),
        (2025, 2008, 1, 0, 1),
        (2025, 2008, 0, 1, 1),
        (2026, 2008, 0, 0, 1),
        (2026, 2009, 0, 0, 0),
        (2026, 2009, 0, 1, 1),
    ],
)
def test_the_count(tax_year: int, birth_year: int, spouse: int, parent: int, count: int) -> None:
    assert _flag(tax_year, birth_year, spouse, parent) == count


@pytest.mark.parametrize("tax_year", [2025, 2026])
def test_the_dataset_does_not_round_and_gives_1_when_no_condition_applies(tax_year: int) -> None:
    data = SOURCE.get(FAMILY, tax_year, CONDITIONS)

    assert data.rounding == NO_ROUNDING
    assert data.values.count_when_none_applies == 1
