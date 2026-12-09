"""The 2026 `ca-mb/renters_credit_monthly_minimum` dataset, checked against Form MB479 (5007-TC,
2025).

Form MB479 line 36: "Enter whichever is more: amount from line 35 or ...". Provisional:
the 2026 figure is derived from the one Manitoba Budget 2026 publishes (see the dataset header).
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
FAMILY = "ca-mb/renters_credit_monthly_minimum"
BUDGET = "https://www.gov.mb.ca/asset_library/en/budget2026/budget2026.pdf"


def test_2026_renters_credit_monthly_minimum_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("52.08"))
    assert data.tax_year == 2026


def test_2026_renters_credit_monthly_minimum_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_monthly_minimum_cites_the_budget() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (BUDGET,)


PROVISIONAL_HEADER = (
    "# Provisional: taken from Manitoba Budget 2026 (Tax Measures, pages 144 to 145, "
    "Renters Affordability     "Tax Credit), fetched 9 Dec 2026; to be confirmed against the 2026 form text when CRA "
    "publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: 625 / 12 = 52.08. The budget fixes the 2026 renters credit at 625; the "
    "2025 form has the line 36 minimum as that credit over 12 months (575 / 12 = 47.91), the "
    "credit a filer under 65 receives."
)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "renters_credit_monthly_minimum" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
