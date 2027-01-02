"""The 2026 higher net income claim of Schedule MB428-A line 9 (guide 5007-PC and the Income Tax Act
(Manitoba) s. 4.6(16.2)(a)): the count is 0 when the net income compared with the filer's (amount 1)
is above the filer's (amount 2), else 1, so equal net incomes claim.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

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
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/family_tax_benefit_higher_net_income_conditions"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",
    "https://web2.gov.mb.ca/laws/statutes/ccsm/i010.php?lang=en",
)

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
    assert data.sources == SOURCES
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("filer", "compared", "count"),
    [("100", "99.99", 1), ("100", "100", 1), ("100", "100.01", 0), ("-5", "-4", 0)],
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
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    text = (
        root / "parameters" / "family_tax_benefit_higher_net_income_conditions" / "2026.yaml"
    ).read_text()

    assert text.startswith("# Provisional:")
    assert "# Derivation: carried forward unchanged from the 2025 file;" in text
