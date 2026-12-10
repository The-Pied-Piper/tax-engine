"""The 2026 `ca-mb/renters_credit_income_rate` dataset, checked against Form MB479 (5007-TC, 2025).

Form MB479 line 32: "Amount from line 6 multiplied by 0.8214% (maximum $328.57)". Provisional: the
2026 rate is the budget's maximum 357.14 over its $40,000 cutoff, at the form's four decimals.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/renters_credit_income_rate"
BUDGET = "https://www.gov.mb.ca/asset_library/en/budget2026/budget2026.pdf"


def test_2026_renters_credit_income_rate_value() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.values == Rate(D("0.008929"))
    assert data.tax_year == 2026


def test_2026_renters_credit_income_rate_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_income_rate_cites_the_budget() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == (BUDGET,)


def test_the_top_up_reaches_its_maximum_by_the_budget_cutoff() -> None:
    rate = SOURCE.get(FAMILY, 2026, RATE).values.value
    maximum = Decimal("357.14")

    assert Decimal("40000") * rate >= maximum
    assert Decimal("39900") * rate < maximum


def test_the_2026_file_is_provisional_and_names_the_budget() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "renters_credit_income_rate" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0].startswith("# Provisional: derived from Manitoba Budget 2026")
    assert "357.14 / 40,000" in lines[1]
