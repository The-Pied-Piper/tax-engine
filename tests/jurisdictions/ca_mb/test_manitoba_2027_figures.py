"""The Manitoba 2027 datasets: each changed figure pinned once with the government source it is
read from, every other figure equal to 2026, and every 2027 file marked provisional.

The 2027 forms are not published. The changed figures are Manitoba's: the Budget Implementation
and Tax Statutes Act, 2026 (S.M. 2026, c. 44) and Manitoba Budget 2026. The brackets, basic
personal amount and credit rate are T4127 (Jan 2027), which says no indexing applies to Manitoba.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
ROOT = manitoba_packages().roots()[Namespace("ca-mb")] / "parameters"
ACT = "https://web2.gov.mb.ca/laws/statutes/2026/pdf/c04426.pdf"
BUDGET = "https://www.gov.mb.ca/asset_library/en/budget2026/budget2026.pdf"

# (family, 2026 figure, 2027 figure): the Act's amended amounts, the budget's table for 2027.
CREDITS = [
    ("homeowners_credit_base_amount", "1600", "1700"),
    ("renters_credit_base_amount", "982.14", "1060.71"),
    ("renters_credit_income_maximum", "357.14", "385.71"),
    ("renters_credit_monthly_minimum", "52.08", "56.25"),
]


@pytest.mark.parametrize(("family", "old", "new"), CREDITS, ids=[c[0] for c in CREDITS])
def test_2027_credit_figure_is_the_published_one(family: str, old: str, new: str) -> None:
    data_2026 = SOURCE.get(f"ca-mb/{family}", 2026, CREDIT)
    data_2027 = SOURCE.get(f"ca-mb/{family}", 2027, CREDIT)

    assert data_2026.values == Credit(D(old))
    assert data_2027.values == Credit(D(new))
    assert (ACT in data_2027.sources, BUDGET in data_2027.sources) == (True, True)


def test_2027_renters_seniors_top_up_rate_is_0_9643_percent() -> None:
    data = SOURCE.get("ca-mb/renters_credit_income_rate", 2027, RATE)

    assert data.values == Rate(D("0.009643"))
    assert data.sources == (BUDGET, ACT)


def test_2027_renters_credit_is_675_plus_the_385_71_top_up() -> None:
    base = SOURCE.get("ca-mb/renters_credit_base_amount", 2027, CREDIT).values
    top_up = SOURCE.get("ca-mb/renters_credit_income_maximum", 2027, CREDIT).values
    minimum = SOURCE.get("ca-mb/renters_credit_monthly_minimum", 2027, CREDIT).values

    assert base.amount - top_up.amount == D("675")
    assert minimum.amount == D("675") / 12


CHANGED = {name for name, _, _ in CREDITS} | {"renters_credit_income_rate"}


def figures(path: Path) -> dict[str, Any]:
    """A dataset's figures: everything but the year and the sources."""
    data = yaml.safe_load(path.read_text())
    return {key: value for key, value in data.items() if key not in {"tax_year", "sources"}}


@pytest.mark.parametrize(
    "family",
    sorted(p.parent.name for p in ROOT.glob("*/2027.yaml") if p.parent.name not in CHANGED),
)
def test_2027_equals_2026_where_nothing_is_published(family: str) -> None:
    assert figures(ROOT / family / "2027.yaml") == figures(ROOT / family / "2026.yaml")


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
