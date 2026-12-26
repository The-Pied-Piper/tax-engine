"""The 2026 `ca/top_up_rate` and `ca/top_up_threshold` datasets, derived from the lowest federal
rate of 14% and the first bracket threshold of 58,523 (Department of Finance report), pinned once
with their source and provisional header.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-d1/5000-d1-25e.txt"
FINANCE_REPORT = "https://www.canada.ca/en/department-finance/services/publications/report-impact-reducing-lowest-marginal-personal-income-tax-rate-non-refundable-tax-credits.html"
PROVISIONAL_HEADER = (
    '# Provisional: derived from the Department of Finance report "Report on the Impact of '
    'Reducing the Lowest Marginal Personal Income Tax Rate on Non-Refundable Tax Credits" and the '
    "2025 form text; to be confirmed against the 2026 form text when CRA publishes it."
)


def test_2026_top_up_rate_is_0_0714() -> None:
    data = SOURCE.get("ca/top_up_rate", 2026, RATE)

    assert data.values == Rate(D("0.0714"))
    assert data.sources == (FINANCE_REPORT, CRA_FORM_TEXT)


def test_2026_top_up_threshold_is_8193_22() -> None:
    data = SOURCE.get("ca/top_up_threshold", 2026, CREDIT)

    assert data.values.amount == D("8193.22")
    assert data.sources == (FINANCE_REPORT, CRA_FORM_TEXT)


@pytest.mark.parametrize("name", ["top_up_rate", "top_up_threshold"])
def test_2026_file_opens_with_the_provisional_header_and_a_derivation(name: str) -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    lines = (root / "parameters" / name / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1].startswith("# Derivation: ")
