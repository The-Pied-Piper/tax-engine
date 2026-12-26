"""The 2026 `ca/top_up_rate` and `ca/top_up_threshold` datasets, derived from the lowest federal
rate of 14% and the first bracket threshold of 58,523 (Department of Finance report), pinned once
with their source and provisional header.
"""

from __future__ import annotations

from decimal import Decimal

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
FINANCE_REPORT = "https://www.canada.ca/en/department-finance/services/publications/report-impact-reducing-lowest-marginal-personal-income-tax-rate-non-refundable-tax-credits.html"


def _lines(name: str) -> list[str]:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    return (root / "parameters" / name / "2026.yaml").read_text().splitlines()


def test_2026_top_up_rate_is_0_0714() -> None:
    data = SOURCE.get("ca/top_up_rate", 2026, RATE)

    assert data.values == Rate(D("0.0714"))
    assert data.sources[0] == FINANCE_REPORT


def test_2026_top_up_threshold_is_8193_22() -> None:
    data = SOURCE.get("ca/top_up_threshold", 2026, CREDIT)

    assert data.values.amount == D("8193.22")
    assert data.sources[0] == FINANCE_REPORT


def test_2026_top_up_files_open_with_the_provisional_header_and_a_derivation() -> None:
    for name in ("top_up_rate", "top_up_threshold"):
        lines = _lines(name)

        assert lines[0].startswith("# Provisional: derived from the Department of Finance report")
        assert lines[1].startswith("# Derivation: ")
