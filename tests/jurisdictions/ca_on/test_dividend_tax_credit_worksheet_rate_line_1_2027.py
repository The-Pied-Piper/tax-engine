"""The 2027 `ca-on/dividend_tax_credit_worksheet_rate_line_1` dataset.

Ontario Budget 2026 annex: the non-eligible dividend tax credit rate is reduced from 2.9863 per cent
to 1.9863 per cent effective January 1, 2027 (S.O. 2026, c. 2, Schedule 15).
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca-on/dividend_tax_credit_worksheet_rate_line_1"


def test_2027_rate_is_the_published_reduced_rate() -> None:
    assert SOURCE.get(FAMILY, 2027, RATE).values == Rate(D("0.019863"))
