"""The 2026 `ca-nt/nt479_line_20_conditions` dataset, Form NT479 (5012-TC) line 20.

Form NT479 (CRA 5012-tc-25e.txt): "If you were under 18 years of age on December 31, 2025, enter "0"
on line 20 and continue on line 21." and "If your spouse or common-law partner claimed the
supplement for your family, enter "0" on line 20 and continue on line 21." Two conditions on the
counts (1 the aged 18 or older flag, equal to 0 when under 18; 2 the answer that the spouse claimed
it, equal to 1 for yes): the count is 0 when either applies, else 1. A count, so nothing is
rounded.
Provisional, carried forward unchanged from 2025 until the 2026 form is published."""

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
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)
FAMILY = "ca-nt/nt479_line_20_conditions"
YEAR = 2026
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt"

# Made up for this test and not registered.
AGED_18 = CountKind("ex/aged_18_or_older")
CLAIMED = CountKind("ex/spouse_claimed")
RESULT = CountKind("ex/line_20_count")


def test_the_two_conditions_are_under_18_and_spouse_claimed_and_give_0() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "You were under 18 years of age on December 31, 2025",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(0), None),)),),
            ),
            Condition(
                "Your spouse or common-law partner claimed the supplement for your family",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1


def test_the_dataset_cites_the_form_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.sources == (CRA_FORM_TEXT,)
    assert data.rounding == NO_ROUNDING


def test_2026_line_20_conditions_read_two_counts_and_no_amount() -> None:
    values = SOURCE.get(FAMILY, 2026, CONDITIONS).values

    assert values.amount_positions_read == frozenset()
    assert values.count_positions_read == frozenset({1, 2})


@pytest.mark.parametrize(
    ("aged_18", "claimed", "count"), [(1, 0, 1), (0, 0, 0), (1, 1, 0), (0, 1, 0)]
)
def test_the_count_is_0_when_either_condition_applies(
    aged_18: int, claimed: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, YEAR, CONDITIONS), (AGED_18, CLAIMED), (), RESULT
    )

    (output,) = capability.compute((Artifact(AGED_18, aged_18), Artifact(CLAIMED, claimed))).outputs

    assert output.kind is RESULT
    assert output.value == count


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = northwest_territories_packages().roots()[Namespace("ca-nt")]
    lines = (
        (root / "parameters" / "nt479_line_20_conditions" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation: carried forward unchanged from the 2025 file")


def test_the_2026_conditions_equal_the_2025_ones() -> None:
    assert (
        SOURCE.get(FAMILY, 2026, CONDITIONS).values == SOURCE.get(FAMILY, 2025, CONDITIONS).values
    )
