"""The 2026 `ca-ns/low_income_reduction_exclusions` dataset, provisional.

Pins the file as shipped: its conditions, rounding, sources and tax year, and the two header
comment lines (the provisional line and the derivation line) that every 2026 file opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_ns as ca_ns_package

FAMILY = "ca-ns/low_income_reduction_exclusions"
PATH = (
    Path(ca_ns_package.__file__).parent
    / "parameters"
    / "low_income_reduction_exclusions"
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
    "family": FAMILY,
    "tax_year": 2026,
    "kind": "conditions",
    "sources": ["https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5003-pc/5003-pc-25e.txt"],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        {
            "text": "Your spouse or common-law partner is claiming the low-income tax reduction",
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
                "On December 31, 2025, you were confined to a prison or a similar institution "
                "for a total of more than six months during 2025"
            ),
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "2", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": (
                "You cannot claim the low-income tax reduction under the age, spouse and parent "
                "conditions"
            ),
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "3", "relation": "equal_to", "than": "0"}
                    ]
                }
            ],
        },
    ],
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_opens_with_the_provisional_and_derivation_lines() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
