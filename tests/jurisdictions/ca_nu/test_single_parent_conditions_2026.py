"""The 2026 `ca-nu/single_parent_conditions` dataset, Form NU479 (5014-TC) line 13.

Guide 5014-PC, "Cost of living supplement for single parents": "You are considered a single parent
if, at any time in 2025, you met all of the following conditions: You are not married or living in
a common-law partnership ... You have custody of a child". Mapped to the T1 answers: one condition
whose two parts both hold (count 1, the parent answer, equal to 1; and either count 2, the partner
answer, equal to 0, or count 3, the single at any time answer, equal to 1). The count is 1 when
it applies, else 0; a count, so nothing is rounded. Provisional:
carried forward unchanged from 2025 until the 2026 form is published."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
)
FAMILY = "ca-nu/single_parent_conditions"
SOURCES = (
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-tc/5014-tc-25e.txt",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5014-pc/5014-pc-25e.txt",
)
PARENT = CountKind("ex/parent")
PARTNER = CountKind("ex/partner")
SINGLE = CountKind("ex/single_at_any_time")
RESULT = CountKind("ex/single_parent")


def test_2026_single_parent_is_a_parent_answer_of_1_and_no_partner_or_single_at_some_time() -> None:
    data = SOURCE.get(FAMILY, 2026, CONDITIONS)

    assert data.values.count_when_any_applies == 1
    assert data.values.count_when_none_applies == 0
    (condition,) = data.values.conditions
    tests = [
        [(each.position, each.relation, each.than) for each in part.tests]
        for part in condition.parts
    ]
    assert tests == [
        [(1, "equal_to", D("1"))],
        [(2, "equal_to", D("0")), (3, "equal_to", D("1"))],
    ]
    assert data.values.amount_positions_read == frozenset()
    assert data.values.count_positions_read == frozenset({1, 2, 3})
    assert data.rounding == NO_ROUNDING
    assert data.sources == SOURCES


@pytest.mark.parametrize(
    ("parent", "partner", "single", "count"),
    [(1, 0, 0, 1), (1, 1, 0, 0), (1, 1, 1, 1), (0, 0, 0, 0), (0, 1, 1, 0)],
)
def test_2026_the_count_is_1_only_for_a_parent_with_no_partner_or_single_at_some_time(
    parent: int, partner: int, single: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2026, CONDITIONS), (PARENT, PARTNER, SINGLE), (), RESULT
    )

    (output,) = capability.compute(
        (Artifact(PARENT, parent), Artifact(PARTNER, partner), Artifact(SINGLE, single))
    ).outputs

    assert output.value == count


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    lines = (
        (root / "parameters" / "single_parent_conditions" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")
