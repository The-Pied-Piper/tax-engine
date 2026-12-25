"""The 2026 partner figure condition for the reduction for dependent children on ON428 line 75,
checked against CRA's Form ON428 text (5006-C).

The dataset is one condition of two parts: a spouse or common-law partner on December 31 (count 1
is 1) and children given (count 2 above 0). The count is 1 when it applies, else 0; nothing is
rounded.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_on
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
FAMILY = "ca-on/on428_line_75_partner_figure_needed_conditions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.txt"

# Made up for this test and not registered: the partner answer, the children and the count.
PARTNER = CountKind("ex/partner")
CHILDREN = CountKind("ex/children")
NEEDED = CountKind("ex/needed")


def test_2026_the_condition_is_a_partner_and_children() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "Had a spouse or common-law partner and gives dependent children",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                    ConditionPart((ConditionTest("count", 2, "more_than", D(0), None),)),
                ),
            ),
        ),
    )
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("partner", "children", "needed"), [(1, 2, 1), (1, 0, 0), (0, 2, 0), (0, 0, 0)]
)
def test_2026_the_partners_figure_is_needed_only_with_a_partner_and_children(
    partner: int, children: int, needed: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (PARTNER, CHILDREN), (), NEEDED
    )

    result = capability.compute((Artifact(PARTNER, partner), Artifact(CHILDREN, children)))

    assert result.outputs == (Artifact(NEEDED, needed),)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = Path(tax_engine.jurisdictions.ca_on.__file__).parent / "parameters"
    lines = (
        (root / "on428_line_75_partner_figure_needed_conditions" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
