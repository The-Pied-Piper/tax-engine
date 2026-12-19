"""The Schedule MB428-A line 5 and 6 credit datasets (2025 and provisional 2026), checked against
Schedule MB428-A (5007-A, 2025).

Line 5: "Age amount for spouse or common-law partner who was born in 1960 or earlier Claim $2,065".
Line 6: "Disability amount for spouse or common-law partner Claim $2,752". The figures are held as
printed; 2026 carries them forward until the 2026 form is published. Both round half-up to the
cent, the project's choice. The conditions datasets are exercised by the lines' own tests.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("family", "amount"),
    [
        ("ca-mb/family_tax_benefit_partner_age_amount_line_5", "2065"),
        ("ca-mb/family_tax_benefit_partner_disability_amount_line_6", "2752"),
    ],
)
def test_the_printed_claim_is_held_whole(year: int, family: str, amount: str) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == CENT
