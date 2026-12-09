"""The 2026 `ca-mb/renters_credit_base_amount` dataset, checked against Form MB479 (5007-TC, 2025).

Form MB479 line 31: the base amount of the renters affordability tax credit.
Provisional: the 2026 figure is the one Manitoba Budget 2026 publishes (see the dataset header).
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
FAMILY = "ca-mb/renters_credit_base_amount"
BUDGET = "https://www.gov.mb.ca/asset_library/en/budget2026/budget2026.pdf"


def test_2026_renters_credit_base_amount_value() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("982.14"))
    assert data.tax_year == 2026


def test_2026_renters_credit_base_amount_rounding() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_base_amount_cites_the_budget() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (BUDGET,)


PROVISIONAL_HEADER = (
    "# Provisional: taken from Manitoba Budget 2026 (Tax Measures, pages 144 to 145, "
    "Renters Affordability     "Tax Credit and seniors top-up), fetched 9 Dec 2026; to be confirmed against the 2026 "
    "form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: 625 + 357.14 = 982.14. The budget fixes the 2026 renters credit at 625 "
    "and the seniors top-up at 357.14, and the 2025 form has line 31 as their sum (575 + "
    "328.57 = 903.57), so line 33 (base minus line 32 at its maximum) is the published 625."
)


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    lines = (
        (root / "parameters" / "renters_credit_base_amount" / "2026.yaml").read_text().splitlines()
    )

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
