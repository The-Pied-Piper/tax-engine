"""The 2025 `ca-mb/personal_tax_credit_conditions` dataset: who can claim the basic credit of
Form MB479 line 7, checked against the Manitoba guide 5007-PC (Personal tax credit, 2025).

The guide: "If you were under 19 years of age at the end of the year, you can only claim this
credit if one of the following applies to you: You had a spouse or common-law partner / You were a
parent / You can claim the Manitoba homeowners affordability tax credit on your 2025 return". The
guide's homeowners affordability tax credit: "You were 16 years of age or older at the end of the
year" and "You paid school tax on a principal residence".

The dataset holds two conditions, in the guide's order. A filer aged 19 or older (the first count,
the aged-19 flag) can claim. A filer who can claim the homeowners credit can claim: aged 16 or
older (the second count, the aged-16 flag) and school tax paid, MB479 line 26 above 0 (the first
amount). The count is 1 when any applies and 0 when none does. It is a count, so nothing is
rounded. The first condition's flag also counts the spouse and parent answers.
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
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/personal_tax_credit_conditions"
HOMEOWNERS = "You can claim the Manitoba homeowners affordability tax credit on your 2025 return"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt"

# Made up for this test and not registered: the two flags, line 26 and the count they give.
AGE_19 = CountKind("ex/age_19_or_older")
AGE_16 = CountKind("ex/age_16_or_older")
LINE_26 = AmountKind("ex/line_26")
CAN_CLAIM = CountKind("ex/can_claim")


def test_2025_conditions_are_aged_19_or_homeowners_credit_and_count_1_when_any_applies() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "You were 19 or older, had a spouse or partner, or were a parent",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),),
            ),
            Condition(
                HOMEOWNERS,
                (
                    ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),
                    ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),
                ),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0


def test_2025_conditions_cite_the_guide_and_do_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


def test_2025_conditions_read_two_counts_and_one_amount() -> None:
    values = SOURCE.get(FAMILY, 2025, CONDITIONS).values

    assert values.count_positions_read == frozenset({1, 2})
    assert values.amount_positions_read == frozenset({1})


@pytest.mark.parametrize(
    ("age_19", "age_16", "line_26", "count"),
    [
        # 19 or older claims whatever line 26 is.
        (1, 1, "0.00", 1),
        (1, 1, "1500.00", 1),
        # Under 19, 16 or older, school tax paid: the homeowners credit, so it claims.
        (0, 1, "0.01", 1),
        (0, 1, "747.95", 1),
        # Under 19 and no school tax (or no days) is line 26 of 0: no claim.
        (0, 1, "0.00", 0),
        # Under 16 does not claim the homeowners credit, so no claim even with school tax.
        (0, 0, "1500.00", 0),
        (0, 0, "0.00", 0),
    ],
)
def test_the_count_is_1_when_19_or_older_or_16_or_older_with_school_tax_and_0_otherwise(
    age_19: int, age_16: int, line_26: str, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(FAMILY, 2025, CONDITIONS), (AGE_19, AGE_16), (LINE_26,), CAN_CLAIM
    )

    result = capability.compute(
        (Artifact(AGE_19, age_19), Artifact(AGE_16, age_16), Artifact(LINE_26, D(line_26)))
    ).outputs

    assert result == (Artifact(CAN_CLAIM, count),)
