"""The 2026 `ca-bc/sales_tax_credit_exclusions` dataset, provisional.

Pins the file as shipped: carried forward unchanged from the 2025 file apart from its tax year, and
the two header comment lines (the provisional line and the derivation line) that every 2026 file
opens with.
"""

from __future__ import annotations

from pathlib import Path

import yaml

import tax_engine.jurisdictions.ca_bc as ca_bc_package

FAMILY = "ca-bc/sales_tax_credit_exclusions"
FOLDER = Path(ca_bc_package.__file__).parent / "parameters" / "sales_tax_credit_exclusions"
PATH = FOLDER / "2026.yaml"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 guide is not yet published."
)


def test_the_2026_file_is_the_2025_file_for_tax_year_2026() -> None:
    carried = yaml.safe_load((FOLDER / "2025.yaml").read_text())
    carried["tax_year"] = 2026

    assert yaml.safe_load(PATH.read_text()) == carried
    assert carried["family"] == FAMILY


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
