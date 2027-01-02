"""The 2025 `ca-qc/schedule_k_more_than_one_dependent_child_conditions` dataset (line 44).

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part A, line 44: "If you did not have a spouse on
December 31, 2025, but you had a dependent child (see line 447 in the guide for the definition),
enter $12,350. If you had more than one dependent child, enter $16,570." The dataset holds one
condition over three counts of dependent children: any of them is more than 1, and a
second: one child of each custody arrangement. The count is 1 when
it applies and 0 when it does not. It is a count, so nothing is rounded.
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
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
# Quebec is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FAMILY = "ca-qc/schedule_k_more_than_one_dependent_child_conditions"
SOURCE_FORM = "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part A"

# Made up for this test and not registered: the number of children and the count it gives.
CHILDREN = CountKind("ex/children")
NOT_SHARED = CountKind("ex/children_not_shared")
SHARED = CountKind("ex/children_shared")
APPLIES = CountKind("ex/applies")


def test_2025_condition_is_more_than_one_dependent_child() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "More than one dependent child",
                (
                    ConditionPart(
                        tuple(ConditionTest("count", n, "more_than", D(1), None) for n in (1, 2, 3))
                    ),
                ),
            ),
            Condition(
                "More than one dependent child, counting both custody arrangements",
                tuple(
                    ConditionPart((ConditionTest("count", n, "more_than", D(0), None),))
                    for n in (2, 3)
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0


def test_2025_condition_cites_the_form_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (SOURCE_FORM,)
    assert data.rounding == NO_ROUNDING


def test_2025_condition_reads_three_counts_and_no_amount() -> None:
    values = SOURCE.get(FAMILY, 2025, CONDITIONS).values

    assert values.count_positions_read == frozenset({1, 2, 3})
    assert values.amount_positions_read == frozenset()


@pytest.mark.parametrize(("children", "count"), [(0, 0), (1, 0), (2, 1), (3, 1), (10, 1)])
def test_the_count_is_1_when_the_condition_applies_and_0_otherwise(
    children: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (CHILDREN, NOT_SHARED, SHARED), (), APPLIES
    )

    result = capability.compute(
        (Artifact(CHILDREN, children), Artifact(NOT_SHARED, 0), Artifact(SHARED, 0))
    ).outputs

    assert result == (Artifact(APPLIES, count),)


@pytest.mark.parametrize(("not_shared", "shared", "count"), [(1, 0, 0), (0, 1, 0), (1, 1, 1)])
def test_one_child_of_each_custody_arrangement_is_more_than_one(
    not_shared: int, shared: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (CHILDREN, NOT_SHARED, SHARED), (), APPLIES
    )

    result = capability.compute(
        (Artifact(CHILDREN, 0), Artifact(NOT_SHARED, not_shared), Artifact(SHARED, shared))
    ).outputs

    assert result == (Artifact(APPLIES, count),)
