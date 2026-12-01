"""The Nunavut form `ca-nu/nu428_credits` (Form NU428, CRA 5014-C): its name, its title as printed
and its export so far: line 25, the credits subtotal that line 26 copies and the lines after it
read.

The part file names the form and its exports; line parts carry the capabilities. The part is read
as YAML and composed here with the real line parts of lines 9 to 25, and the kinds come from the
Nunavut package list in `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import FEDERAL_PARTS, HEADER, compute, value
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART = NU_PARTS / "nu428_credits.yaml"
LINE_25 = "ca-nu/nu428_credits_subtotal_line_25"
LINE_PARTS = (
    "nu428_credits_line_9.yaml",
    "nu428_credits_line_10_input.yaml",
    "nu428_credits_line_13_input.yaml",
    "nu428_credits_line_16_input.yaml",
    "nu428_credits_line_17_input.yaml",
    "nu428_credits_line_18_input.yaml",
    "nu428_credits_line_19.yaml",
    "nu428_credits_line_20.yaml",
    "nu428_credits_line_21.yaml",
    "nu428_credits_line_22.yaml",
    "nu428_credits_line_23.yaml",
    "nu428_credits_line_24.yaml",
    "nu428_credits_line_25.yaml",
)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == "ca-nu/nu428_credits"
    assert form["title"] == "Form NU428: Nunavut Tax"
    assert form["required"] is True


def test_the_form_exports_line_25_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_25]
    assert list(part["form"]) == ["name", "title", "required", "exports"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


def test_the_export_is_a_registered_non_negative_amount_kind() -> None:
    kinds = nunavut_kinds()

    assert LINE_25 in kinds.identifiers()
    kind = kinds.kind(LINE_25)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


@pytest.mark.parametrize(
    ("salary", "line_25"),
    [("20000", "20418.75"), ("30000", "21077.75"), ("70000", "23643.23"), ("200000", "23707.58")],
)
def test_the_real_form_part_and_the_line_parts_compose_to_line_25(
    take_home_service: TakeHomeService, salary: str, line_25: str
) -> None:
    service = take_home_service(
        HEADER, PART.read_text(encoding="utf-8"), *FEDERAL_PARTS, *LINE_PARTS
    )

    assert value(compute(service, salary), LINE_25) == D(line_25)
