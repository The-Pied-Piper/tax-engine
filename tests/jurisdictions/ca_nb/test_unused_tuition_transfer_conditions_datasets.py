"""The `ca-nb/unused_tuition_transfer_conditions` datasets (2025 and provisional 2026), the Note on
Schedule NB(S11) back (5004-S11, 2025).

"If your spouse or common-law partner is claiming an amount for you on line 58120 or line 58640
of their Form NB428, you cannot transfer your unused provincial tuition amount to your (or your
spouse's or common-law partner's) parent or grandparent." The condition holds when both answers
are 1, and the count is then 0; 2026 carries the 2025 wording until the 2026 schedule is
published.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import CONDITIONS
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
def test_the_count_is_0_when_the_one_condition_applies(year: int) -> None:
    data = SOURCE.get("ca-nb/unused_tuition_transfer_conditions", year, CONDITIONS)

    assert data.values.count_when_any_applies == 0
    (condition,) = data.values.conditions
    assert [(t.position, t.relation, t.than) for part in condition.parts for t in part.tests] == [
        (1, "equal_to", D("1")),
        (2, "equal_to", D("1")),
    ]
