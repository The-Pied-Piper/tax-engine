"""The `ca-on/dependent_children_amount_line_75` dataset, Form ON428 (CRA 5006-C) line 75:
"Reduction for dependent children born in 2007 or later: Line 75 and line 60969: Number of
dependent children multiplied by $544 =".

The printed $544 is the amount for each child, claimed whole, so it is the `credit` kind and
rounds half-up to the cent, the project's choice, as the form states no rounding rule. 2026 is
provisional: the 2026 form is not published, so the 2025 figure is indexed by 1.9% (544 x 1.019 =
554.34) to the nearest dollar, 554, the rise that takes the basic reduction from 294 to 300.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FAMILY = "ca-on/dependent_children_amount_line_75"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5006-c/5006-c-25e.txt"


@pytest.mark.parametrize(("year", "amount"), [(2025, "544"), (2026, "554")])
def test_the_dataset_value_rounding_and_sources(year: int, amount: str) -> None:
    data = SOURCE.get(FAMILY, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)
    assert data.tax_year == year


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")]
    lines = (
        (root / "parameters" / "dependent_children_amount_line_75" / "2026.yaml")
        .read_text()
        .splitlines()
    )

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")
