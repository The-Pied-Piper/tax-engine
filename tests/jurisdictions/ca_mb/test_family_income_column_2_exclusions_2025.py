"""The 2025 `ca-mb/family_income_column_2_exclusions` dataset: when column 2 of Form MB479 lines 1
to 5 is not completed.

Manitoba guide 5007-PC: "do not complete lines 1 to 5 in column 2" when the partner died in the
year; Form MB479 line 60890 says the same for separate principal residences for medical reasons.
Column 2 is the partner's, so a filer without one does not complete it either.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/family_income_column_2_exclusions"


def _condition(text: str, position: int, than: int) -> Condition:
    return Condition(
        text, (ConditionPart((ConditionTest("count", position, "equal_to", D(than), None),)),)
    )


def test_2025_conditions_are_the_two_answers_and_no_partner() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            _condition("Your spouse or common-law partner died in the year", 1, 1),
            _condition(
                "You and your spouse or common-law partner occupied separate principal "
                "residences for medical reasons at the end of the year",
                2,
                1,
            ),
            _condition(
                "You did not have a spouse or common-law partner at the end of the year", 3, 0
            ),
        ),
    )
    assert data.values.count_when_none_applies == 1
    assert data.sources == (
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt",
    )
    assert data.rounding == NO_ROUNDING
