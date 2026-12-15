"""The 2025 `ca-mb/family_tax_benefit_spouse_amount_conditions` dataset, Schedule MB428-A line 2
(5007-a-25e.txt).

The line is claimed when the MB428 line it reads is above 0 (amount 1): the count is 1 when it
applies and 0 when it does not, nothing rounded.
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
FAMILY = "ca-mb/family_tax_benefit_spouse_amount_conditions"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-a/5007-a-25e.txt"


def test_2025_family_tax_benefit_spouse_amount_conditions_condition() -> None:
    data = SOURCE.get(FAMILY, 2025, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                (
                    "Amount for dependent spouse or common-law partner claimed on line 58120 of "
                    "your Form MB428"
                ),
                (ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0
    assert data.rounding == NO_ROUNDING
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.tax_year == 2025
