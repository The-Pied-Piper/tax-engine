"""The 2025 `ca/federal_dividend_tax_credit_rate_line_6` and `_line_7` datasets.

Federal Worksheet 5000-D1 (2025), "Line 40425 - Federal dividend tax credit": line 6 "... Line B
Multiplied by 9.0301% =" and line 7 "... Line C = multiplied by 15.0198% =". Each rounds half-up to
the cent, the project's choice, as the form states no rounding rule. The 2026 files are in
`test_carried_forward_2026.py`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo

SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-d1/5000-d1-25e.txt"


@pytest.mark.parametrize(
    ("line", "rate"), [("6", "0.090301"), ("7", "0.150198")], ids=["line_6", "line_7"]
)
def test_the_2025_rate_is_the_printed_rate_rounded_half_up_to_the_cent(
    line: str, rate: str
) -> None:
    data = SOURCE.get(f"ca/federal_dividend_tax_credit_rate_line_{line}", 2025, RATE)

    assert data.values == Rate(Decimal(rate))
    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
