"""The `ca-nb/unused_tuition_transfer_maximum` datasets (2025 and provisional 2026), Schedule
NB(S11) line 14 (5004-S11, 2025).

"Line 14: Amount from line 2 of the previous page (maximum $5,000)". The 2025 figure is held as
printed; 2026 carries it forward until the 2026 schedule is published. Both round half-up to the
cent, the project's choice, as the form states no rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
    new_brunswick_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    new_brunswick_packages().roots(), new_brunswick_parameter_parsers(), new_brunswick_units()
)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_maximum_is_5000_rounded_half_up_to_the_cent(year: int) -> None:
    data = SOURCE.get("ca-nb/unused_tuition_transfer_maximum", year, AMOUNT)

    assert data.values == Amount(D("5000"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
