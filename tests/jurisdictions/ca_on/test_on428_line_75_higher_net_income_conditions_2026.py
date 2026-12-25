"""The 2026 higher net income condition for the reduction for dependent children on ON428 line 75,
checked against CRA's Form ON428 text (5006-C).

Form ON428, above line 75: only the individual with the higher net income claims. The dataset is
one condition, read on the net income compared with the filer's (amount 1), which is the partner's
or, with no partner, the filer's own, and the filer's net income (amount 2). The count is 0 when it
applies, else 1; nothing is rounded.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_on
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
FAMILY = "ca-on/on428_line_75_higher_net_income_conditions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.txt"

# Made up for this test and not registered: the two net incomes and the count they give.
COMPARED = AmountKind("ex/compared_net_income")
FILER = AmountKind("ex/filer_net_income")
CLAIM = CountKind("ex/claim")


def test_2026_the_condition_is_the_compared_net_income_above_the_filers() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "The net income compared with the filer's is above the filer's net income",
                (ConditionPart((ConditionTest("amount", 1, "more_than", None, 2),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("filer", "compared", "count"),
    [("100", "0", 1), ("100", "99.99", 1), ("100", "100", 1), ("100", "101", 0), ("-5", "-4", 0)],
)
def test_2026_the_count_is_0_only_when_the_compared_net_income_is_above(
    filer: str, compared: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (), (COMPARED, FILER), CLAIM
    )

    result = capability.compute((Artifact(COMPARED, D(compared)), Artifact(FILER, D(filer))))

    assert result.outputs == (Artifact(CLAIM, count),)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = Path(tax_engine.jurisdictions.ca_on.__file__).parent / "parameters"
    lines = (
        (root / "on428_line_75_higher_net_income_conditions" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
