"""The 2026 `ca-mb/personal_tax_credit_conditions` dataset, provisional.

Pins the file as shipped: its conditions, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb as ca_mb_package

FAMILY = "ca-mb/personal_tax_credit_conditions"
PATH = (
    Path(ca_mb_package.__file__).parent
    / "parameters"
    / "personal_tax_credit_conditions"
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
EXPECTED: dict[str, Any] = {
    "family": "ca-mb/personal_tax_credit_conditions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": ["https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt"],
    "rounding": "none",
    "count_when_any_applies": "1",
    "conditions": [
        {
            "text": "You were 19 or older, had a spouse or partner, or were a parent",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "1", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": (
                "You can claim the Manitoba homeowners affordability tax credit on your 2025 return"
            ),
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "2", "relation": "equal_to", "than": "1"}
                    ]
                },
                {
                    "tests": [
                        {"reads": "amount", "position": "1", "relation": "more_than", "than": "0"}
                    ]
                },
            ],
        },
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
