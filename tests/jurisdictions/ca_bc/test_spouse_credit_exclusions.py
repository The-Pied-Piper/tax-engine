"""The `ca-bc/spouse_credit_exclusions` dataset (2025, and 2026 carried forward, provisional): the
conditions that bar the additional credit for a spouse or common-law partner (line 10) of Form BC479
on top of those of `ca-bc/sales_tax_credit_exclusions`, checked against the British Columbia Tax
Information for 2025 (CRA 5010-PC).

The guide's section "Sales tax credit": "If you are claiming the additional credit for your spouse
or common-law partner (line 10), your spouse or common-law partner must have been a resident of
British Columbia on December 31, 2025"; the shared partner answer also counts a partner who died
during the year (the form says "on December 31"). The answers, in order: partner not a resident on
December 31, partner died, then the count of `ca-bc/sales_tax_credit_exclusions` (position 3, a
count read as barred when it is 0).

The count is 0 when any applies and 1 when none does. It is a count, so nothing is rounded.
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
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/spouse_credit_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5010-pc/5010-pc-25e.txt"

# Made up for this test and not registered: the answers and the count they give.
ANSWERS = tuple(CountKind(f"ex/answer_{number}") for number in range(1, 5 + 1))
ALLOWED = CountKind("ex/allowed")


def _condition(text: str, position: int, than: int) -> Condition:
    return Condition(
        text, (ConditionPart((ConditionTest("count", position, "equal_to", D(than), None),)),)
    )


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_count_is_0_when_the_partner_is_not_a_resident_or_died_or_the_credit_is_barred(
    year: int,
) -> None:
    data = SOURCE.get(FAMILY, year, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            _condition(
                "Spouse or common-law partner not a resident of British Columbia on December 31",
                1,
                1,
            ),
            _condition("Spouse or common-law partner died in the year", 2, 1),
            _condition(
                "Sales tax credit barred for you or your spouse or common-law partner", 3, 0
            ),
            _condition(
                "Spouse or common-law partner confined to a prison or similar institution at the "
                "end of the year and for more than six months in total for the year",
                4,
                1,
            ),
            _condition(
                "Spouse or common-law partner exempt from income tax at the end of the year", 5, 1
            ),
        ),
    )
    assert data.values.count_positions_read == frozenset({1, 2, 3, 4, 5})
    assert data.values.amount_positions_read == frozenset()
    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("not_resident", "died", "sales_not_barred", "confined", "exempt", "count"),
    [
        (0, 0, 1, 0, 0, 1),
        (1, 0, 1, 0, 0, 0),
        (0, 1, 1, 0, 0, 0),
        (0, 0, 0, 0, 0, 0),
        (0, 0, 1, 1, 0, 0),
        (0, 0, 1, 0, 1, 0),
    ],
)
def test_any_one_answer_gives_0_and_all_clear_gives_1(
    not_resident: int, died: int, sales_not_barred: int, confined: int, exempt: int, count: int
) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, 2025, CONDITIONS), ANSWERS, (), ALLOWED)
    given = tuple(
        Artifact(kind, value)
        for kind, value in zip(
            ANSWERS, (not_resident, died, sales_not_barred, confined, exempt), strict=True
        )
    )

    assert capability.compute(given).outputs == (Artifact(ALLOWED, count),)
