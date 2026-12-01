"""The Northwest Territories form `ca-nt/nt428_credits` (Form NT428, CRA 5012-C): its name, its
title as printed and its export so far, line 10, the age amount.

The part file names the form and its exports; line parts carry the capabilities. The part is read
as YAML, and the kinds come from the Northwest Territories package list in `support.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt428_credits.yaml"
)
LINE_10 = "ca-nt/nt428_age_amount_line_10"


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == "ca-nt/nt428_credits"
    assert form["title"] == "Form NT428: Northwest Territories Tax"
    assert form["required"] is True


def test_the_form_exports_line_10_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_10]
    assert list(part["form"]) == ["name", "title", "required", "exports"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


def test_the_export_is_a_registered_non_negative_amount_kind() -> None:
    kinds = northwest_territories_kinds()

    assert LINE_10 in kinds.identifiers()
    kind = kinds.kind(LINE_10)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
