"""The 2025 `ca-on/s2_spouse_income_limit` dataset (`threshold_rate` kind), Schedule ON(S2) line 5.

Form text (CRA 5006-s2-25e.txt): "Enter the amount from line 26000 of their return on line 5 if it
is $52,886 or less. If it is more than $52,886, enter the result of the following calculation:
Amount from line 8 of their Form ON428 divided by 5.05%". The threshold and rate are printed, so
the dataset holds them as printed; the result is a dollars-and-cents line, so it rounds half-up to
the cent, the project's choice, as the form states no rounding rule.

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
FAMILY = "ca-on/s2_spouse_income_limit"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-s2/5006-s2-25e.txt"
YEAR = 2025


def test_2025_s2_spouse_income_limit_is_52886_and_5_05_percent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D("52886"))


def test_2025_s2_spouse_income_limit_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_s2_spouse_income_limit_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.sources == (CRA_FORM_TEXT,)
