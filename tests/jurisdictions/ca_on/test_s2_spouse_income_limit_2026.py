"""The 2026 `ca-on/s2_spouse_income_limit` dataset, provisional: the threshold is the first Ontario
bracket's upper bound and the rate its rate, from T4127 (Jan 2026) Table 8.1, until CRA publishes
the 2026 Schedule ON(S2); its source comment in the file says "to be confirmed".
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
T4127_URL = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"
YEAR = 2026


def test_2026_s2_spouse_income_limit_is_53891_and_5_05_percent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.values == ThresholdRate(rate=Rate(D("0.0505")), threshold=D("53891"))


def test_2026_s2_spouse_income_limit_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_s2_spouse_income_limit_is_provisional_from_t4127() -> None:
    data = SOURCE.get(FAMILY, YEAR, THRESHOLD_RATE)
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    first_line = (
        (root / "parameters" / "s2_spouse_income_limit" / "2026.yaml")
        .read_text(encoding="utf-8")
        .splitlines()[0]
    )

    assert data.sources == (T4127_URL,)
    assert first_line.startswith("# Provisional: ")
