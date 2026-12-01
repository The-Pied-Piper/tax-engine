"""The Northwest Territories form `ca-nt/nt428_credits` (Form NT428, CRA 5012-C): its name, its
title as printed and its export so far: line 24, the credits subtotal that line 25 copies and the
lines after it read.

The part file names the form and its exports; line parts carry the capabilities. The part is read
as YAML and composed here with the real line parts of lines 9 to 24, and the kinds come from the
Northwest Territories package list in `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART = NT_PARTS / "nt428_credits.yaml"
LINE_24 = "ca-nt/nt428_credits_subtotal_line_24"
LINE_PARTS = (
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_13_input.yaml",
    "nt428_credits_line_16_input.yaml",
    "nt428_credits_line_17_input.yaml",
    "nt428_credits_line_18.yaml",
    "nt428_credits_line_19.yaml",
    "nt428_credits_line_20.yaml",
    "nt428_credits_line_21.yaml",
    "nt428_credits_line_22.yaml",
    "nt428_credits_line_23.yaml",
    "nt428_credits_line_24.yaml",
)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == "ca-nt/nt428_credits"
    assert form["title"] == "Form NT428: Northwest Territories Tax"
    assert form["required"] is True


def test_the_form_exports_line_24_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_24]
    assert list(part["form"]) == ["name", "title", "required", "exports"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


def test_the_export_is_a_registered_non_negative_amount_kind() -> None:
    kinds = northwest_territories_kinds()

    assert LINE_24 in kinds.identifiers()
    kind = kinds.kind(LINE_24)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


@pytest.mark.parametrize(
    ("salary", "line_24"),
    [("20000", "18986.75"), ("30000", "19645.75"), ("70000", "22211.23"), ("200000", "22275.58")],
)
def test_the_real_form_part_and_the_line_parts_compose_to_line_24(
    take_home_service: TakeHomeService, salary: str, line_24: str
) -> None:
    service = take_home_service(
        HEADER, PART.read_text(encoding="utf-8"), *FEDERAL_PARTS, *LINE_PARTS
    )

    assert value(compute(service, salary), LINE_24) == D(line_24)
