"""The 2026 `ca-bc/renters_credit_threshold` dataset
(Form BC479 line 40),
from the BC government page (provisional)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import tax_engine.jurisdictions.ca_bc
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
FAMILY = "ca-bc/renters_credit_threshold"
BC_PAGE = (
    "https://www2.gov.bc.ca/gov/content/taxes/income-taxes/personal/credits/renters-tax-credit"
)


def test_2026_renters_credit_threshold_is_the_bc_published_figure() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=Decimal("66189"))


def test_2026_renters_credit_threshold_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(Decimal("0.01"), RoundingMode.HALF_UP)


def test_2026_renters_credit_threshold_cites_the_bc_page() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (BC_PAGE,)


def test_2026_renters_credit_threshold_says_in_its_header_that_it_is_provisional() -> None:
    text = (
        Path(tax_engine.jurisdictions.ca_bc.__file__).parent
        / "parameters"
        / FAMILY.split("/")[1]
        / "2026.yaml"
    ).read_text(encoding="utf-8")

    assert text.startswith("# Provisional: taken from the Government of British Columbia page")
    assert "$66,189" in text
