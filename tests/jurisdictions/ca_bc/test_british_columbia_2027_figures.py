"""The British Columbia 2027 datasets: Budget 2026 pauses indexation of the brackets and the
non-refundable credits at their 2026 levels for 2027 to 2030, so every 2027 figure is the 2026 one.

The sources are the Government of British Columbia pages "B.C. basic personal income tax credits"
and "B.C. Provincial budget tax changes" and T4127 (Jan 2027) Table 8.1 (British Columbia: 50,363,
100,728, 115,648, 140,430, 190,405, 265,545) and Table 8.2 (basic amount 13,216). The 2027 forms are
not published, so every file is provisional.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_bc
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.rate import RATE, Rate
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(), british_columbia_parameter_parsers()
)
ROOT = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "parameters"


def _figures(path: Path) -> dict[str, Any]:
    loaded = yaml.safe_load(path.read_text())
    assert isinstance(loaded, dict)
    loaded.pop("tax_year")
    return loaded


# Each figure Budget 2026 pauses, as the government pages print it for 2026 and 2027.
PAUSED: list[tuple[str, dict[str, str]]] = [
    ("age_income_threshold", {"amount": "44119.00"}),
    ("age_maximum", {"amount": "5927.00"}),
    ("basic_personal_amount", {"amount": "13216"}),
    ("donations_income_threshold_line_5", {"amount": "265545.00"}),
    ("eligible_dependant_amount_base", {"amount": "12449.00"}),
    ("eligible_dependant_amount_maximum", {"amount": "11317"}),
    ("medical_expense_dollar_limit", {"amount": "2748"}),
    ("s2_spouse_income_limit", {"threshold": "50363", "rate": "0.056"}),
    ("spouse_amount_base", {"amount": "12449.00"}),
    ("spouse_amount_maximum", {"amount": "11317"}),
    ("tax_reduction_base_amount", {"amount": "25570"}),
    ("tax_reduction_basic", {"amount": "690"}),
]
# The renter's credit is excepted from the pause, but no 2027 amount is published, so its figures
# fall under the carried test below.


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2026.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2027.yaml")
    )


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    first, second, *_ = path.read_text().splitlines()

    assert first.startswith("# Provisional: ")
    assert second.startswith("# Derivation: ")


@pytest.mark.parametrize(("family", "figures"), PAUSED, ids=[p[0] for p in PAUSED])
def test_2027_paused_figure_is_the_printed_one(family: str, figures: dict[str, str]) -> None:
    loaded = _figures(ROOT / family / "2027.yaml")

    assert {key: loaded[key] for key in figures} == figures


@pytest.mark.parametrize(
    "family",
    sorted(
        {p.parent.name for p in ROOT.glob("*/2027.yaml")}
        - {family for family, _ in PAUSED}
        - {"brackets_lines_2_to_8", "brackets_lines_9_to_15", "minimum_tax_rate"}
    ),
)
def test_2027_carried_figure_equals_2026(family: str) -> None:
    assert _figures(ROOT / family / "2027.yaml") == _figures(ROOT / family / "2026.yaml")


def test_2027_basic_personal_amount_is_13216() -> None:
    assert SOURCE.get("ca-bc/basic_personal_amount", 2027, CREDIT).values.amount == D("13216")


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_and_rates() -> None:
    low = SOURCE.get("ca-bc/brackets_lines_2_to_8", 2027, BRACKETS).values
    high = SOURCE.get("ca-bc/brackets_lines_9_to_15", 2027, BRACKETS).values

    assert [(b.lower, b.rate) for b in low.brackets][:3] == [
        (D("0.00"), D("0.056")),
        (D("50363.00"), D("0.077")),
        (D("100728.00"), D("0.105")),
    ]
    assert [(b.lower, b.rate) for b in high.brackets][-2:] == [
        (D("190405.00"), D("0.168")),
        (D("265545.00"), D("0.205")),
    ]


def test_2027_minimum_tax_rate_is_the_lowest_bc_rate_over_the_lowest_federal_rate() -> None:
    # Income Tax Act (British Columbia) s. 4.68: 5.6 / 14, rounded to the nearest one-thousandth.
    data = SOURCE.get("ca-bc/minimum_tax_rate", 2027, RATE)

    assert data.values == Rate(D("0.400"))
    assert data.values.value == D("0.056") / D("0.14")
