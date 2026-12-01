"""The 2026 NT428 age amount worksheet limit, derived from the 2026 age figures.

The worksheet's "or more, enter 0" figure is not a dataset: it follows from the threshold, the
maximum and the rate. The 2025 form prints 103,702; the unconfirmed 2026 figures give 105,779
(the figure TD1NT 2026 prints), the 2025 relation carried forward.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.rate import RATE
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(), northwest_territories_parameter_parsers()
)


def _limit(year: int) -> Decimal:
    threshold = SOURCE.get("ca-nt/age_income_threshold", year, CREDIT).values.amount
    maximum = SOURCE.get("ca-nt/age_maximum", year, CREDIT).values.amount
    rate = SOURCE.get("ca-nt/age_rate", year, RATE).values.value
    return (threshold + maximum / rate).quantize(D("1"), rounding=ROUND_HALF_UP)


def test_the_2025_limit_is_the_printed_103702() -> None:
    assert _limit(2025) == D("103702")


def test_the_2026_limit_is_105779() -> None:
    assert _limit(2026) == D("105779")
