"""The 2026 `ca-bc/dividend_tax_credit_worksheet_rate_line_1` dataset, published forward from 2025.

Worksheet 5010-D (2025) line 1: "... multiplied by 1.96% =". Provisional: the 2026 form is not
published, so the 2025 printed figure, rounding and source also hold for 2026, as the BC
page confirms.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
FAMILY = "ca-bc/dividend_tax_credit_worksheet_rate_line_1"
BC_PAGE = "https://www2.gov.bc.ca/gov/content/taxes/income-taxes/personal/credits/basic"


def test_2026_rate_is_the_same_as_2025() -> None:
    published = SOURCE.get(FAMILY, 2026, RATE)
    original = SOURCE.get(FAMILY, 2025, RATE)

    assert published.values == Rate(D("0.0196"))
    assert published.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert published.values == original.values
    assert published.sources == (
        *original.sources,
        BC_PAGE,
    )


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-bc")]
    lines = (
        (root / "parameters" / "dividend_tax_credit_worksheet_rate_line_1" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == (
        "# Provisional: taken from the Government of British Columbia page "
        '"B.C. basic personal income tax credits" (2026 table, updated 20 April 2026, '
        "fetched 9 Dec 2026); "
        "to be confirmed against the 2026 form text when CRA publishes it."
    )
    assert lines[1] == (
        "# Derivation: the BC page prints the 2026 credit rate "
        "for other than eligible dividends as 1.96% (same as 2025)."
    )
