"""The 2026 `ca-bc/sales_tax_credit_exclusions` dataset, provisional.

Pins the file as shipped: carried forward unchanged from the 2025 file apart from its tax year, and
the two header comment lines (the provisional line and the derivation line) that every 2026 file
opens with.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_bc as ca_bc_package

FAMILY = "ca-bc/sales_tax_credit_exclusions"
PATH = (
    Path(ca_bc_package.__file__).parent / "parameters" / "sales_tax_credit_exclusions" / "2026.yaml"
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
    "family": "ca-bc/sales_tax_credit_exclusions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": ["https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5010-pc/5010-pc-25e.txt"],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        {
            "text": "Confined to a prison or similar institution at the end of the year "
            "and for more than six months in total for the year",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "1", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Return of a person who died in 2025",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "2", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Pre-bankruptcy return or in-bankruptcy return",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "3", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Not a resident of British Columbia on December 31",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "4", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Exempt from income tax at the end of the year",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "5", "relation": "equal_to", "than": "1"}
                    ]
                }
            ],
        },
        {
            "text": "Spouse or common-law partner is claiming the sales tax credit for both of you",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "6", "relation": "equal_to", "than": "1"}
                    ]
                },
                {
                    "tests": [
                        {"reads": "count", "position": "9", "relation": "equal_to", "than": "1"}
                    ]
                },
            ],
        },
        {
            "text": "Spouse or common-law partner confined to a prison or similar "
            "institution at the end of the year and for more than six months in "
            "total for the year",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "7", "relation": "equal_to", "than": "1"}
                    ]
                },
                {
                    "tests": [
                        {"reads": "count", "position": "9", "relation": "equal_to", "than": "1"}
                    ]
                },
            ],
        },
        {
            "text": "Spouse or common-law partner exempt from income tax at the end of the year",
            "parts": [
                {
                    "tests": [
                        {"reads": "count", "position": "8", "relation": "equal_to", "than": "1"}
                    ]
                },
                {
                    "tests": [
                        {"reads": "count", "position": "9", "relation": "equal_to", "than": "1"}
                    ]
                },
            ],
        },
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
