"""The Prince Edward Island 2027 datasets: the figures T4127 (Jan 2027) prints pinned once with
their source, every other figure equal to 2026, and every 2027 file marked provisional with a
derivation.

The 2027 forms are not published. T4127 (Jan 2027) Tables 8.1 and 8.19 print the brackets, the
lowest rate and the basic personal amount; the Government of Prince Edward Island page for 2027
could not be fetched, so every other figure is carried forward from 2026.
"""

from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_pe.support import (
    prince_edward_island_packages,
    prince_edward_island_parameter_parsers,
    prince_edward_island_units,
)

D = Decimal
PACKAGES = prince_edward_island_packages()
SOURCE = YamlParameterSource(
    PACKAGES.roots(), prince_edward_island_parameter_parsers(), prince_edward_island_units()
)
ROOT = PACKAGES.roots()[Namespace("ca-pe")] / "parameters"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
PROVISIONAL_PREFIX = "# Provisional: "


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_and_rates() -> None:
    data = SOURCE.get("ca-pe/brackets", 2027, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.095"), D("0.00")),
        (D("33928.00"), D("0.1347"), D("3223.16")),
        (D("65820.00"), D("0.166"), D("7519.01")),
        (D("106890.00"), D("0.1762"), D("14336.63")),
        (D("142520.00"), D("0.19"), D("20614.64")),
        (D("200000.00"), D("0.2"), D("31535.84")),
    ]
    assert data.values.up_to is None
    assert data.sources == (T4127,)


def test_2027_basic_personal_amount_is_the_table_8_19_total_claim_amount() -> None:
    data = SOURCE.get("ca-pe/basic_personal_amount", 2027, CREDIT)

    assert data.values.amount == D("15000")
    assert data.sources == (T4127,)


def test_2027_credit_rate_is_the_lowest_table_8_1_rate() -> None:
    data = SOURCE.get("ca-pe/credit_rate", 2027, RATE)

    assert data.values.value == D("0.095")
    assert data.sources == (T4127,)


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    data = SOURCE.get("ca-pe/s2_spouse_income_limit", 2027, THRESHOLD_RATE)

    assert (data.values.threshold, data.values.rate.value) == (D("33928"), D("0.095"))
    assert data.sources == (T4127,)


SOURCED = {"brackets", "basic_personal_amount", "credit_rate", "s2_spouse_income_limit"}
KINDS: dict[str, ParameterKind[Any]] = {
    "amount": AMOUNT,
    "amount_by_band": AMOUNT_BY_BAND,
    "conditions": CONDITIONS,
    "credit": CREDIT,
    "rate": RATE,
    "rounding_only": ROUNDING_ONLY,
}


def _kind_of(path: Path) -> ParameterKind[Any]:
    found = re.search(r"^kind: (\w+)$", path.read_text(), re.MULTILINE)
    assert found is not None
    return KINDS[found.group(1)]


CARRIED = sorted(
    (p.parent.name, _kind_of(p)) for p in ROOT.glob("*/2026.yaml") if p.parent.name not in SOURCED
)


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-pe/{family}", 2026, kind)
    new = SOURCE.get(f"ca-pe/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith(PROVISIONAL_PREFIX)
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
