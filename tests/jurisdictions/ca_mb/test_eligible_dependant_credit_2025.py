"""The 2025 datasets of MB479 line 13, the credit for an eligible dependant, checked against Form
MB479 (5007-TC, 2025) and guide 5007-PC.

Line 13: "Credit for an eligible dependant claimed on line 58160 of your Form MB428 Claim $195". The
claim is printed, so it is held as printed, claimed whole: the `credit` kind. The credit is claimed
when the amount on MB428 line 16 is above 0 (guide: "if you claimed the amount for an eligible
dependant on line 58160").
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
AMOUNT = "ca-mb/eligible_dependant_credit_amount_line_13"
CONDITIONS_FAMILY = "ca-mb/eligible_dependant_credit_conditions"


def test_2025_eligible_dependant_credit_is_195_rounded_half_up_to_the_cent() -> None:
    data = SOURCE.get(AMOUNT, 2025, CREDIT)

    assert data.values == Credit(amount=D("195"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_eligible_dependant_credit_applies_when_the_mb428_amount_is_above_0() -> None:
    values = SOURCE.get(CONDITIONS_FAMILY, 2025, CONDITIONS).values

    assert values.count_when_any_applies == 1
    assert values.count_when_none_applies == 0
    (condition,) = values.conditions
    tests = [
        (part.tests[0].position, part.tests[0].relation, part.tests[0].than)
        for part in condition.parts
    ]
    assert tests == [
        (1, "more_than", D("0")),
        (2, "equal_to", D("0")),
        (1, "equal_to", D("0")),
        (2, "equal_to", D("0")),
    ]
