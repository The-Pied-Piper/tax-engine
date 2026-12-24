"""The 2026 `ca-bc/spouse_credit_exclusions` dataset, provisional.

Pins the file as shipped: carried forward unchanged from the 2025 file apart from its tax year, and
the two header comment lines (the provisional line and the derivation line) that every 2026 file
opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_bc as ca_bc_package

FAMILY = "ca-bc/spouse_credit_exclusions"
PATH = Path(ca_bc_package.__file__).parent / "parameters" / "spouse_credit_exclusions" / "2026.yaml"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 guide is not yet published."
)


def _income_condition(text: str, position: str) -> dict[str, Any]:
    return {
        "text": text,
        "parts": [
            {
                "tests": [
                    {"reads": "count", "position": position, "relation": "equal_to", "than": "1"}
                ]
            },
            {
                "tests": [
                    {"reads": "amount", "position": "1", "relation": "more_than", "than": "21750"},
                    {"reads": "amount", "position": "1", "relation": "equal_to", "than": "21750"},
                ]
            },
        ],
    }


EXPECTED: dict[str, Any] = {
    "family": "ca-bc/spouse_credit_exclusions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": ["https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5010-pc/5010-pc-25e.txt"],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        {
            "text": "Spouse or common-law partner not a resident of British Columbia on "
            "December 31",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "1", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Sales tax credit barred for you or your spouse or common-law partner",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "2", "relation": "equal_to", "than": "0"}
                    ]
                }
            ],
        },
        _income_condition(
            "Spouse or common-law partner incarcerated and adjusted family net income $21,750 "
            "or more",
            "3",
        ),
        _income_condition(
            "Spouse or common-law partner exempted from income tax and adjusted family net "
            "income $21,750 or more",
            "4",
        ),
    ],
}


def test_the_2026_file_holds_the_pinned_conditions() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_is_for_tax_year_2026_of_this_family() -> None:
    data = yaml.safe_load(PATH.read_text())

    assert data["family"] == FAMILY
    assert data["tax_year"] == 2026


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
