"""The 2026 `ca-qc/cwb_maximum_with_eligible_dependant` dataset, provisional.

Pins the file as shipped: its figures, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

FAMILY = "ca-qc/cwb_maximum_with_eligible_dependant"
PATH = (
    Path(ca_qc_package.__file__).parent
    / "parameters"
    / "cwb_maximum_with_eligible_dependant"
    / "2026.yaml"
)
PROVISIONAL_HEADER = (
    "# Provisional: derived from the 2025 form's line 21 rule and Quebec Finance's 2026 "
    "work premium thresholds; to be confirmed against the 2026 form text when CRA "
    "publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: 20% x (12,808 - 2,400) = 2,081.60; 12,808 is Quebec's 2026 general "
    "work premium reduction threshold, one adult."
)
EXPECTED: dict[str, Any] = {
    "family": "ca-qc/cwb_maximum_with_eligible_dependant",
    "tax_year": 2026,
    "kind": "credit",
    "sources": [
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s6/5005-s6-25e.txt",
        "Quebec Ministere des Finances, Parameters of the Personal Income Tax System "
        "for 2026 (Nov 2025), Table 3, "
        "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/finances/"
        "publications-adm/parametres/AUTEN_IncomeTax2026.pdf",
    ],
    "rounding": {"increment": "0.01", "mode": "half_up"},
    "amount": "2081.60",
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


def test_the_2026_maximum_is_20_percent_of_the_threshold_less_the_base() -> None:
    derived = Decimal("0.2") * (Decimal("12808") - Decimal("2400"))

    assert Decimal(EXPECTED["amount"]) == derived.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
