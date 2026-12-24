"""The 2026 `ca-mb/basic_credit_spouse_exclusions` dataset, provisional.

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
    / "basic_credit_spouse_exclusions"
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
    "family": "ca-mb/basic_credit_spouse_exclusions",
    "tax_year": 2026,
    "kind": "conditions",
    "sources": ["https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt"],
    "rounding": "none",
    "count_when_any_applies": "0",
    "conditions": [
        _condition(
            "Your spouse or common-law partner was confined to a prison or a similar institution "
            "at the end of the year and was there for six months or more during the year",
            "1",
            "1",
        ),
        _condition("You were claimed as a dependant by anyone on their Form MB428", "2", "1"),
        _condition(
            "You were confined to a prison or a similar institution at the end of the year and "
            "you were there for six months or more during the year",
            "3",
            "1",
        ),
        _condition(
            "Your spouse or common-law partner is claiming a transfer of part or all of your age "
            "amount or your disability amount on their Schedule MB(S2)",
            "4",
            "1",
        ),
        _condition(
            "Another person is claiming a transfer of part or all of your disability amount on "
            "line 58480 of their Form MB428",
            "5",
            "1",
        ),
        _condition("You were not a resident of Manitoba at the end of the year", "6", "1"),
        _condition(
            "Your spouse or common-law partner is claiming this credit for both of you", "7", "1"
        ),
        _condition(
            "You did not have a spouse or common-law partner at the end of the year", "8", "0"
        ),
    ],
}


def test_the_2026_file_holds_the_pinned_figures() -> None:
    assert yaml.safe_load(PATH.read_text()) == EXPECTED


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = PATH.read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER
