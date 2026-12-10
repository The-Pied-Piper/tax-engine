"""The 2026 `ca-mb/renters_credit_income_rate` dataset, derived from Manitoba Budget 2026.

Form MB479 line 32: "Amount from line 6 multiplied by 0.8214% (maximum $328.57)". Provisional: the
2026 rate is the budget's maximum 357.14 over its $40,000 cutoff, held exact.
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

    assert data.values == Rate(D("0.0089285"))
    assert data.tax_year == 2026


def test_2026_renters_credit_income_rate_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_income_rate_cites_the_budget() -> None:
    data = SOURCE.get(FAMILY, 2026, RATE)

    assert data.sources == (BUDGET,)


def test_the_top_up_reaches_its_maximum_at_the_budget_cutoff() -> None:
    rate = SOURCE.get(FAMILY, 2026, RATE).values.value
    maximum = Decimal("357.14")

    assert Decimal("40000") * rate == maximum
    assert Decimal("39999") * rate < maximum


PROVISIONAL_HEADER = (
    "# Provisional: derived from Manitoba Budget 2026 (Tax Measures, page 144, Renters "
    "Affordability Tax Credit seniors top-up), fetched 9 Dec 2026; to be confirmed against "
    "the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the budget prints the 2026 maximum 357.14 (table, pages 144 to 145) and "
    'no rate; it gives the cutoff "family net income of less than $40,000" for the 2027 '
    "top-up, applied here to 2026. In 2025 the form's rate is that year's maximum over the "
    "cutoff (328.57 / 40,000 = 0.821425%, printed 0.8214%), so 2026 is held exact at "
    "357.14 / 40,000 = 0.89285%, with no rounding of the rate until the 2026 form prints one."
)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "renters_credit_income_rate" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
