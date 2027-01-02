"""The 2026 `ca-qc/schedule_b_line_20_conditions` dataset, provisional.

Pins the file as shipped: its figures, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from decimal import ROUND_CEILING, Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

D = Decimal
FAMILY = "ca-qc/schedule_b_line_20_conditions"
PATH = (
    Path(ca_qc_package.__file__).parent
    / "parameters"
    / "schedule_b_line_20_conditions"
    / "2026.yaml"
)
PROVISIONAL_HEADER = (
    "# Provisional: derived from the published 2026 amounts of Schedule B; to be "
    "confirmed against the 2026 form text when Revenu Quebec publishes it."
)
DERIVATION_START = "# Derivation: the printed 2025 limit $64,699 is"
EXPECTED: dict[str, Any] = {
    "family": "ca-qc/schedule_b_line_20_conditions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": [
        "Quebec Ministere des Finances, Parameters of the Personal Income Tax System for 2026 "
        "(Nov 2025), Table 3, https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/finances/"
        "publications-adm/parametres/AUTEN_IncomeTax2026.pdf",
        "Revenu Quebec TP-1.D.B-V (2025-12), Schedule B, Part A",
    ],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        {
            "text": "You did not have a spouse on December 31, 2026, and the "
            "amount on line 18 is more than $66,027",
            "parts": [
                {
                    "tests": [
                        {
                            "reads": "amount",
                            "position": "1",
                            "relation": "more_than",
                            "than": "66027",
                        }
                    ]
                }
            ],
        }
    ],
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_limit_is_the_sum_of_the_2026_amounts_over_18_75_percent() -> None:
    limit = (D("2172") + D("3986") + D("3541") + D("2681")) / D("0.1875")

    assert limit.to_integral_value(rounding=ROUND_CEILING) == D("66027")


def test_the_2026_file_is_for_tax_year_2026_of_this_family() -> None:
    data = yaml.safe_load(PATH.read_text())

    assert data["family"] == FAMILY
    assert data["tax_year"] == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1].startswith(DERIVATION_START)
    assert lines[1].endswith("so $66,027.")
