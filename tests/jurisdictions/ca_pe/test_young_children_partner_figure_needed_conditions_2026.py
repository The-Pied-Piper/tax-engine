"""The 2026 partner figure condition for the amount for young children on PE428 line 18, checked
against CRA's guide 5002-PC text (line 58230).

The dataset is one condition of two parts: a spouse or common-law partner on December 31 (count 1
is 1) and a child counted (amount 1 above 0). The count is 1 when it applies, else 0; nothing is
rounded.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_pe
import tax_engine.registrations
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

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-pe/young_children_partner_figure_needed_conditions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt"

# Made up for this test and not registered: the partner answer, the total and the count.
PARTNER = CountKind("ex/partner")
TOTAL = AmountKind("ex/total")
NEEDED = CountKind("ex/needed")


def test_2026_the_condition_is_a_partner_and_a_counted_child() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "Had a spouse or common-law partner and a child is counted for the amount for "
                "young children",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                    ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),
                ),
            ),
        ),
    )
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("partner", "total", "needed"), [(1, "12", 1), (1, "0", 0), (0, "12", 0), (0, "0", 0)]
)
def test_2026_the_partners_figure_is_needed_only_with_a_partner_and_a_child(
    partner: int, total: str, needed: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (PARTNER,), (TOTAL,), NEEDED
    )

    result = capability.compute((Artifact(PARTNER, partner), Artifact(TOTAL, D(total))))

    assert result.outputs == (Artifact(NEEDED, needed),)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "parameters"
    lines = (
        (root / "young_children_partner_figure_needed_conditions" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
