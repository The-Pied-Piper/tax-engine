"""The 2026 lower net income condition for the amount for young children on PE428 line 18, checked
against CRA's guide 5002-PC text (line 58230).

Guide line 58230: only the person with the lower net income claims. The dataset is one condition,
read on the filer's net income (amount 1) and the net income compared with it (amount 2), which is
the partner's or, with no partner, the filer's own. The count is 0 when it applies, else 1;
nothing is rounded.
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
FAMILY = "ca-pe/young_children_lower_net_income_conditions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt"

# Made up for this test and not registered: the two net incomes and the count they give.
FILER = AmountKind("ex/filer_net_income")
COMPARED = AmountKind("ex/compared_net_income")
CLAIM = CountKind("ex/claim")


def test_2026_the_condition_is_the_filers_net_income_above_the_compared_one() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "The filer's net income is above the net income compared with it",
                (ConditionPart((ConditionTest("amount", 1, "more_than", None, 2),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("filer", "compared", "count"),
    [("100", "0", 0), ("100", "99.99", 0), ("100", "100", 1), ("100", "101", 1), ("-5", "-6", 0)],
)
def test_2026_the_count_is_0_only_when_the_filers_net_income_is_above(
    filer: str, compared: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (), (FILER, COMPARED), CLAIM
    )

    result = capability.compute((Artifact(FILER, D(filer)), Artifact(COMPARED, D(compared))))

    assert result.outputs == (Artifact(CLAIM, count),)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "parameters"
    lines = (
        (root / "young_children_lower_net_income_conditions" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
