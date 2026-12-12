"""The 2026 `ca-ns/eligible_dependant_amount_base` dataset, Form NS428 (5003-c-25e.txt), Line 14,
the 2026 maximum 11,932 plus the carried floor 874: claimed whole (the `credit` kind). Rounds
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
FAMILY = "ca-ns/eligible_dependant_amount_base"
SOURCES = (
    "https://notices.novascotia.ca/files/ftb-taxation/ftb-tn-personal-income-tax-indexation-update-2025-12-31.pdf",
    "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5003-c/5003-c-25e.txt",
)
YEAR = 2026


def test_2026_eligible_dependant_amount_base_is_12806_00() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.values == Credit(amount=D("12806.00"))


def test_2026_eligible_dependant_amount_base_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_eligible_dependant_amount_base_cites_its_sources() -> None:
    data = SOURCE.get(FAMILY, YEAR, CREDIT)

    assert data.sources == SOURCES


def test_the_2026_file_is_provisional() -> None:
    root = nova_scotia_packages().roots()[Namespace("ca-ns")]
    path = root / "parameters" / FAMILY.split("/")[1] / "2026.yaml"

    assert path.read_text().splitlines()[0].startswith("# Provisional:")
