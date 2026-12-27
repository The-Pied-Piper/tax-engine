"""The `ca-bc/sales_tax_credit_exclusions` dataset (2025):
the conditions that bar the sales tax credit (lines 9 and 10) of Form BC479, checked against the
British Columbia Tax Information for 2025 (CRA 5010-PC).

The guide's section "Sales tax credit": "You or your spouse are not eligible for this credit if any
of the following conditions apply to either of you: ... You were confined to a prison or a similar
institution at the end of the year and you have been confined for more than six months in total for
the year that you are claiming the credit / You were exempt from income tax at the end of the year";
"Do not claim this credit on a return for a person who died in 2025"; "The British Columbia sales
tax credit cannot be claimed on your pre-bankruptcy return or in-bankruptcy return"; "You can claim
this credit if, on December 31, 2025, you were a resident of British Columbia". The answers, in
order: confined, died, bankrupt, not a resident on December 31, exempt from income tax; then the
partner claiming the credit for both ("you and your spouse or common-law partner need to decide who
will claim the sales tax credit for the both of you"); then the partner confined to a prison and the
partner exempt from income tax (the "either of you" list), which bar the sales tax credit and
line 10 with it (`ca-bc/spouse_credit_exclusions` reads this count).

One condition per printed sentence, each on one yes or no answer (1 for yes) in the order above:
the count is 0 when any applies and 1 when none does. It is a count, so nothing is rounded.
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
FAMILY = "ca-bc/sales_tax_credit_exclusions"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5010-pc/5010-pc-25e.txt"
TEXTS = (
    (
        "Confined to a prison or similar institution at the end of the year and for more than six "
        "months in total for the year"
    ),
    "Return of a person who died in 2025",
    "Pre-bankruptcy return or in-bankruptcy return",
    "Not a resident of British Columbia on December 31",
    "Exempt from income tax at the end of the year",
    "Spouse or common-law partner is claiming the sales tax credit for both of you",
    (
        "Spouse or common-law partner confined to a prison or similar institution at the end "
        "of the year and for more than six months in total for the year"
    ),
    "Spouse or common-law partner exempt from income tax at the end of the year",
)

# Made up for this test and not registered: the answers and the count they give.
ANSWERS = tuple(CountKind(f"ex/answer_{number}") for number in range(1, 9 + 1))
ALLOWED = CountKind("ex/allowed")


PARTNER_POSITIONS = (6, 7, 8)
PARTNER = 9


def _condition(position: int, text: str) -> Condition:
    parts = [ConditionPart((ConditionTest("count", position, "equal_to", D(1), None),))]
    if position in PARTNER_POSITIONS:
        parts.append(ConditionPart((ConditionTest("count", PARTNER, "equal_to", D(1), None),)))
    return Condition(text, tuple(parts))


def test_the_count_is_0_when_any_of_the_8_answers_is_yes() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0, tuple(_condition(number, text) for number, text in enumerate(TEXTS, start=1))
    )
    assert data.values.count_positions_read == frozenset(range(1, 9 + 1))
    assert data.values.amount_positions_read == frozenset()


def test_the_dataset_cites_the_guide_and_does_not_round() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.sources == (GUIDE,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("yes", "count"), [(None, 1), *[(position, 0) for position in range(1, 8 + 1)]]
)
def test_one_yes_answer_gives_0_and_all_no_gives_1(yes: int | None, count: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, 2025, CONDITIONS), ANSWERS, (), ALLOWED)
    given = tuple(
        Artifact(kind, int(yes == number or number == PARTNER))
        for number, kind in enumerate(ANSWERS, start=1)
    )

    assert capability.compute(given).outputs == (Artifact(ALLOWED, count),)


@pytest.mark.parametrize("position", PARTNER_POSITIONS)
def test_a_partner_answer_of_yes_bars_nothing_without_a_partner(position: int) -> None:
    capability = CountByConditions(SOURCE.get(FAMILY, 2025, CONDITIONS), ANSWERS, (), ALLOWED)
    given = tuple(
        Artifact(kind, int(number == position)) for number, kind in enumerate(ANSWERS, start=1)
    )

    assert capability.compute(given).outputs == (Artifact(ALLOWED, 1),)
