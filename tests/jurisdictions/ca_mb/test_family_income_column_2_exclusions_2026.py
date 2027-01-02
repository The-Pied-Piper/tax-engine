"""The 2026 `ca-mb/family_income_column_2_exclusions` dataset, provisional.

Pins the file as shipped: its conditions, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb as ca_mb_package

PATH = (
    Path(ca_mb_package.__file__).parent
    / "parameters"
    / "family_income_column_2_exclusions"
    / "2026.yaml"
)
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 guide is not yet published."
)


def _condition(text: str, position: str, than: str) -> dict[str, Any]:
    return {
        "text": text,
        "parts": [
            {
                "tests": [
                    {"reads": "count", "position": position, "relation": "equal_to", "than": than}
                ]
            }
        ],
    }


EXPECTED: dict[str, Any] = {
    "family": "ca-mb/family_income_column_2_exclusions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": [
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",
        "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-tc/5007-tc-25e.txt",
    ],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        _condition("Your spouse or common-law partner died in the year", "1", "1"),
        _condition(
            "You and your spouse or common-law partner occupied separate principal residences "
            "for medical reasons at the end of the year",
            "2",
            "1",
        ),
        _condition(
            "You did not have a spouse or common-law partner at the end of the year", "3", "0"
        ),
    ],
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
