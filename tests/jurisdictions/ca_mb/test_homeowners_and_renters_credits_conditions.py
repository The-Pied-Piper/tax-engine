"""The `ca-mb/homeowners_and_renters_credits_conditions` dataset for 2025 and 2026: who can claim
the homeowners and renters affordability tax credits (MB479 lines 28 and 39).

Manitoba guide 5007-PC, "Individuals who qualify" for each credit: "You were a resident of Manitoba
at the end of the year / You were 16 years of age or older at the end of the year".

Two conditions on counts: count 1 (equal to 0 for under 16) and count 2 (equal to 1 for not a
resident of Manitoba at the end of the year). The count is 0 when either applies and 1 when neither
does; nothing is rounded. The 2026 file is provisional, carried forward from 2025.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/homeowners_and_renters_credits_conditions"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_conditions_are_under_16_or_not_resident_give_0(year: int) -> None:
    data = SOURCE.get(FAMILY, year, CONDITIONS)

    assert data.values == ConditionList(
        0,
        (
            Condition(
                "You were under 16 years of age at the end of the year",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(0), None),)),),
            ),
            Condition(
                "You were not a resident of Manitoba at the end of the year",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
        ),
    )
