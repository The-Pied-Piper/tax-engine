"""The `ca-on/s2_spouse_income_limit` dataset (`threshold_rate` kind), Schedule ON(S2) line 5.

Form text (CRA 5006-s2-25e.txt): "Enter the amount from line 26000 of their return on line 5 if it
is $52,886 or less. If it is more than $52,886, enter the result of the following calculation:
Amount from line 8 of their Form ON428 divided by 5.05%". The threshold and rate are printed, so
the dataset holds them as printed; the result is a dollars-and-cents line, so it rounds half-up to
the cent, the project's choice, as the form states no rounding rule.

2026 is provisional: the threshold is the first Ontario bracket's upper bound and the rate its rate,
from T4127 (Jan 2026) Table 8.1, until CRA publishes the 2026 schedule; its source comment is "to
be confirmed" in the file.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE, ThresholdRate
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/s2_spouse_income_limit"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-s2/5006-s2-25e.txt"
T4127_URL = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_limit_is_52886_and_5_05_percent_to_the_half_up_cent_and_cites_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, THRESHOLD_RATE)

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D("52886"))
    assert data.tax_year == 2025
    assert data.rounding == CENT
    assert data.sources == (CRA_FORM_TEXT,)


def test_2026_limit_is_the_first_ontario_bracket_from_t4127_and_provisional() -> None:
    data = SOURCE.get(FAMILY, 2026, THRESHOLD_RATE)
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    first_line = (
        (root / "parameters" / "s2_spouse_income_limit" / "2026.yaml")
        .read_text(encoding="utf-8")
        .splitlines()[0]
    )

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D("53891"))
    assert data.tax_year == 2026
    assert data.rounding == CENT
    assert data.sources == (T4127_URL,)
    assert first_line.startswith("# Provisional: ")
