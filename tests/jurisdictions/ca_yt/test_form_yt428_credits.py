"""The Yukon form `ca-yt/yt428_credits` (Form YT428, CRA 5011-C): its name, its title as printed and
its export so far, line 28, composed with the real line parts."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART = YT_PARTS / "yt428_credits.yaml"
LINE_28 = "ca-yt/yt428_credits_subtotal_line_28"
LINE_PARTS = (
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_10_input.yaml",
    "yt428_credits_line_11_input.yaml",
    "yt428_credits_line_12_input.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_16.yaml",
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_24.yaml",
    "yt428_credits_line_25_input.yaml",
    "yt428_credits_line_25.yaml",
    "yt428_credits_line_26_input.yaml",
    "yt428_credits_line_27_input.yaml",
    "yt428_credits_line_28.yaml",
)


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == "ca-yt/yt428_credits"
    assert form["title"] == "Form YT428: Yukon Tax"
    assert form["required"] is True


def test_the_form_exports_line_28_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_28]
    assert list(part["form"]) == ["name", "title", "required", "exports"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


def test_the_export_is_a_registered_non_negative_amount_kind() -> None:
    kind = yukon_kinds().kind(LINE_28)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


@pytest.mark.parametrize(
    ("salary", "line_28"),
    [("20000", "18744.75"), ("30000", "19403.75"), ("70000", "21969.23")],
)
def test_the_real_form_part_and_the_line_parts_compose_to_line_28(
    take_home_service: TakeHomeService, salary: str, line_28: str
) -> None:
    service = take_home_service(
        HEADER, PART.read_text(encoding="utf-8"), *FEDERAL_PARTS, *LINE_PARTS
    )

    assert value(compute(service, salary), LINE_28) == D(line_28)
