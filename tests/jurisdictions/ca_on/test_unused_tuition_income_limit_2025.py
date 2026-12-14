"""The 2025 `ca-on/unused_tuition_income_limit` dataset, Schedule ON(S11) line 2 (5006-s11-25e).

"Enter the amount from line 26000 of your return on line 2 if it is $52,886 or less. If it is more
than $52,886, enter the result of the following calculation: Amount from line 8 of your Form ON428
divided by 5.05% =". Rounds half-up to the cent, the project's choice, as the form states no
rounding rule.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/unused_tuition_income_limit"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-s11/5006-s11-25e.txt"
YEAR = 2025


def test_2025_threshold_and_rate_are_52886_and_5_05_percent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D("52886"))


def test_2025_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.sources == (CRA_FORM_TEXT,)
