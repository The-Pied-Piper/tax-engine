"""The 2026 `ca-ns/eligible_dependant_amount_income_floor` dataset, Form NS428 (5003-c-25e.txt),
Line 15 "$874", indexed under s.22A of the Act to 888: claimed whole (the `credit` kind). Rounds
half-up to the cent, the project's choice, as the form states no rounding rule. Provisional.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    nova_scotia_packages().roots(),
    nova_scotia_parameter_parsers(),
)
FAMILY = "ca-ns/eligible_dependant_amount_income_floor"
SOURCES = (
    "https://nslegislature.ca/sites/default/files/legc/statutes/income%20tax.pdf",
    "https://www.novascotia.ca/personal-income-tax-rates-and-indexation",
)
YEAR = 2026


def test_2026_eligible_dependant_amount_income_floor_is_888() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("888"))


def test_2026_eligible_dependant_amount_income_floor_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_eligible_dependant_amount_income_floor_cites_its_sources() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.sources == SOURCES


def test_the_2026_file_is_provisional() -> None:
    root = nova_scotia_packages().roots()[Namespace("ca-ns")]
    path = root / "parameters" / FAMILY.split("/")[1] / "2026.yaml"

    assert path.read_text().splitlines()[0].startswith("# Provisional:")
