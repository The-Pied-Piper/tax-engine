"""The 2026 `ca-qc/schedule_k_line_44_more_than_one_child_amount` dataset, provisional.

Pins the file as shipped: its figures, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

FAMILY = "ca-qc/schedule_k_line_44_more_than_one_child_amount"
PATH = (
    Path(ca_qc_package.__file__).parent
    / "parameters"
    / "schedule_k_line_44_more_than_one_child_amount"
    / "2026.yaml"
)
PROVISIONAL_PREFIX = (
    "# Provisional: taken from Ministere des Finances du Quebec, "
    "Bulletin d'information 2026-9 (10 December 2026)"
)
DERIVATION_PREFIX = "# Derivation: "
EXPECTED: dict[str, Any] = {
    "family": "ca-qc/schedule_k_line_44_more_than_one_child_amount",
    "tax_year": 2026,
    "kind": "credit",
    "sources": [
        "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part A",
        "Ministere des Finances du Quebec, Bulletin d'information 2026-9 "
        "(10 December 2026), section 1.3.2, Table 1 and notes 46 and 47",
    ],
    "rounding": {"increment": "0.01", "mode": "half_up"},
    "amount": "16955",
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_is_for_tax_year_2026_of_this_family() -> None:
    data = yaml.safe_load(PATH.read_text())

    assert data["family"] == FAMILY
    assert data["tax_year"] == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0].startswith(PROVISIONAL_PREFIX)
    assert lines[1].startswith(DERIVATION_PREFIX)
