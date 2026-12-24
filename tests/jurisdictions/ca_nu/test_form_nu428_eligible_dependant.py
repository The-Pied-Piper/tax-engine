"""The Nunavut form `ca-nu/nu428_eligible_dependant` (lines 14 to 16).

The part file names the form; the line parts carry the capabilities. The form is split from the
NU428 form so the young-children chart can read line 16 (line 58160) without a form cycle, and it
carries the same printed title as the form it is split from. Its one export is line 16. The part is
read as YAML.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu

PART = (
    Path(tax_engine.jurisdictions.ca_nu.__file__).parent
    / "manifests"
    / "2025"
    / "nu428_credits_eligible_dependant.yaml"
)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == "ca-nu/nu428_eligible_dependant"
    assert form["title"] == "Form NU428: Nunavut Tax"
    assert form["required"] is True


def test_the_form_exports_line_16_and_holds_no_capability_of_its_own() -> None:
    part = _part()

    assert part["form"]["exports"] == ["ca-nu/nu428_eligible_dependant_amount_line_16"]
    assert part["capabilities"] == []
