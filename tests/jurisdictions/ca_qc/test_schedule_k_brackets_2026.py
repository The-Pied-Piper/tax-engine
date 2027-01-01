"""The 2026 `ca-qc/schedule_k_brackets` dataset, provisional.

Pins the file as shipped: its figures, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

FAMILY = "ca-qc/schedule_k_brackets"
PATH = Path(ca_qc_package.__file__).parent / "parameters" / "schedule_k_brackets" / "2026.yaml"
PROVISIONAL_HEADER = (
    "# Provisional: taken from Ministere des Finances du Quebec, Bulletin d'information "
    "2026-9 (10 December 2026), section 1.3.2, Table 1 and notes 46 and 47, not printed "
    "on a 2026 form; to be confirmed against the 2026 form text when Revenu Quebec "
    "publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: the two contribution rates are the 2026 rates of the bulletin for a "
    "single person (8.07% on the first $5,000, note 46, and 12.11% above, note 47); line "
    "82 for column B is the first rate on $5,000 (0.0807 x 5,000 = 403.50), the same "
    "relation the 2025 form prints (0.0784 x 5,000 = 392.00), because the 2026 form is "
    "not yet published."
)
EXPECTED: dict[str, Any] = {
    "family": "ca-qc/schedule_k_brackets",
    "tax_year": 2026,
    "kind": "brackets",
    "sources": [
        "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C",
        "Ministere des Finances du Quebec, Bulletin d'information 2026-9 "
        "(10 December 2026), section 1.3.2, Table 1 and notes 46 and 47",
    ],
    "rounding": "none",
    "brackets": [
        {"from": "0.00", "rate": "0.0807", "tax_at_start": "0.00"},
        {"from": "5000.00", "rate": "0.1211", "tax_at_start": "403.50"},
    ],
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_is_for_tax_year_2026_of_this_family() -> None:
    data = yaml.safe_load(PATH.read_text())

    assert data["family"] == FAMILY
    assert data["tax_year"] == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
