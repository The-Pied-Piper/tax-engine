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


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2026.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2027.yaml")
    )


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_is_the_2026_figures_under_a_provisional_and_derivation_header(
    path: Path,
) -> None:
    first, second, *_ = path.read_text().splitlines()

    assert first.startswith("# Provisional: ")
    assert second.startswith("# Derivation: ")
    assert _figures(path) == _figures(path.parent / "2026.yaml")


def test_2027_basic_personal_amount_is_13216() -> None:
    assert SOURCE.get("ca-bc/basic_personal_amount", 2027, CREDIT).values.amount == D("13216")


def test_2027_brackets_start_at_the_2026_thresholds() -> None:
    low = SOURCE.get("ca-bc/brackets_lines_2_to_8", 2027, BRACKETS).values
    high = SOURCE.get("ca-bc/brackets_lines_9_to_15", 2027, BRACKETS).values

    assert [b.lower for b in low.brackets][:3] == [D("0.00"), D("50363.00"), D("100728.00")]
    assert [b.lower for b in high.brackets][-1] == D("265545.00")
