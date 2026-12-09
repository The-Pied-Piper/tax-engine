"""The 2026 `ca/other_payments_line_9_over_limit_conditions` dataset, Federal Worksheet 5000-D1
"Line 25000 - Other payments deduction", line 9 limit.

Provisional: the limit is CRA's published 2026 old age security repayment threshold, $95,323
($93,454 for 2025), from the CRA indexation page, until the 2026 form is published.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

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
FAMILY = "ca/other_payments_line_9_over_limit_conditions"
YEAR = 2026
CRA_INDEXATION_PAGE = (
    "https://www.canada.ca/en/revenue-agency/services/tax/individuals/"
    "frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html"
)


def test_2026_condition_is_line_9_more_than_95323() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "the amount on line 9 is more than $95,323",
                (ConditionPart((ConditionTest("amount", 1, "more_than", D("95323"), None),)),),
            ),
        ),
    )
    assert data.rounding == NO_ROUNDING


def test_2026_dataset_cites_the_indexation_page() -> None:
    data = SOURCE.get(FAMILY, YEAR, CONDITIONS)

    assert CRA_INDEXATION_PAGE in data.sources


# Made up for this test and not registered.
LINE_9 = AmountKind("ex/line_9")
OVER_LIMIT = CountKind("ex/line_9_over_limit")


@pytest.mark.parametrize(
    ("line_9", "count"), [("-1", 0), ("0", 0), ("95323", 0), ("95323.01", 1), ("200000", 1)]
)
def test_the_count_is_1_only_above_95323(line_9: str, count: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, YEAR, CONDITIONS), (), (LINE_9,), OVER_LIMIT)

    (output,) = capability.compute((Artifact(LINE_9, D(line_9)),)).outputs

    assert output.kind is OVER_LIMIT
    assert output.value == count
