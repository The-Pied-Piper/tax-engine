"""The 2026 condition for reading the partner's net income for Form MB479 lines 15 and 16: a spouse
or common-law partner on December 31 (count 1 is 1) and a disabled dependant (count 2 above 0) or a
dependent child (count 3 above 0).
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
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/dependant_credit_partner_figure_needed_conditions"
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",)

# Made up for this test and not registered: the partner answer, the dependants, the children and
# the count.
PARTNER = CountKind("ex/partner")
DEPENDANTS = CountKind("ex/dependants")
CHILDREN = CountKind("ex/children")
NEEDED = CountKind("ex/needed")


def test_2026_the_condition_is_a_partner_and_a_dependant_or_a_child() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "Had a spouse or common-law partner and has a disabled dependant or a "
                "dependent child",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                    ConditionPart(
                        (
                            ConditionTest("count", 2, "more_than", D(0), None),
                            ConditionTest("count", 3, "more_than", D(0), None),
                        )
                    ),
                ),
            ),
        ),
    )
    assert data.sources == SOURCES
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("partner", "dependants", "children", "needed"),
    [(1, 1, 0, 1), (1, 0, 2, 1), (1, 0, 0, 0), (0, 1, 2, 0)],
)
def test_2026_the_partners_figure_is_needed_only_with_a_partner_and_a_counted_dependant(
    partner: int, dependants: int, children: int, needed: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (PARTNER, DEPENDANTS, CHILDREN), (), NEEDED
    )

    result = capability.compute(
        (
            Artifact(PARTNER, partner),
            Artifact(DEPENDANTS, dependants),
            Artifact(CHILDREN, children),
        )
    )

    assert result.outputs == (Artifact(NEEDED, needed),)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    text = (
        root / "parameters" / "dependant_credit_partner_figure_needed_conditions" / "2026.yaml"
    ).read_text()

    assert text.startswith("# Provisional:")
    assert "# Derivation: carried forward unchanged from the 2025 file;" in text
