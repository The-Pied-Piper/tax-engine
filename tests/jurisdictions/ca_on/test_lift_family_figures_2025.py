"""The 2025 Ontario LIFT Part B printed figures, checked against CRA's ON428-A, Part B.

2025 Schedule ON428-A (form 5006-A), Part B, "If you had a spouse or common-law partner at the end
of the year": line 36 "Family income threshold 65,0000.00", whose printed figure is a misprint for
65,000.00 (twice the 32,500.00 individual threshold); line 39 "Applicable rate 5%", applied by
line 40 "Line 38 multiplied by the percentage from line 39" to line 38. Both lines are
dollars-and-cents boxes, so each figure rounds half-up to the cent.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
ON428_A_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-a/5006-a-25e.txt"
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2025_family_income_threshold_is_65000_not_the_misprinted_figure() -> None:
    data = SOURCE.get("ca-on/lift_family_income_threshold", 2025, CREDIT)

    assert data.values == Credit(D("65000.00"))
    assert data.rounding == CENT
    assert data.sources == (ON428_A_TEXT,)


def test_2025_family_rate_is_5_percent() -> None:
    data = SOURCE.get("ca-on/lift_family_rate", 2025, RATE)

    assert data.values == Rate(D("0.05"))
    assert data.rounding == CENT
    assert data.sources == (ON428_A_TEXT,)
