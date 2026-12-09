"""The 2026 `ca-bc/medical_expense_dollar_limit` dataset: $2,748, published on the Government of
British Columbia basic tax credits page (the 2025 form prints $2,689 on Form BC428 line 50). It
rounds half-up to the cent, the project's choice, as the form states no rounding rule. Provisional:
the 2026 form is not published.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)

D = Decimal
FAMILY = "ca-bc/medical_expense_dollar_limit"
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(),
    british_columbia_parameter_parsers(),
    british_columbia_units(),
)


def test_2026_figure_is_2748() -> None:
    data = SOURCE.get(FAMILY, 2026, AMOUNT)

    assert data.values == Amount(D("2748"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.tax_year == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = british_columbia_packages().roots()[Namespace("ca-bc")]
    lines = (root / "parameters" / FAMILY.split("/")[1] / "2026.yaml").read_text().splitlines()

    assert lines[0] == (
        "# Provisional: taken from the Government of British Columbia page "
        '"B.C. basic personal income tax credits" (2026 table, updated 20 April 2026, '
        "fetched 9 Dec 2026); "
        "to be confirmed against the 2026 form text when CRA publishes it."
    )
    assert lines[1] == (
        "# Derivation: the BC page's medical expense row prints \"Credit reduced by lesser of "
        '3% of net income or $2,748 (2026) or $2,689 (2025)", so 2026 is 2,748, '
        "indexed at BC's 2.2%."
    )
