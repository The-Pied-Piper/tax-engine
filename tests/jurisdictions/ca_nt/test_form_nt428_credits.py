"""The Northwest Territories form `ca-nt/nt428_credits` (Form NT428, CRA 5012-C): its name, its
title as printed and its exports: line 24, the credits subtotal that line 25 copies and the lines
after it read, worksheet line 4 of the age amount and line 10 before its printed maximum check
(which the return summary's marginal rate reads), and line 51, the total non-refundable credits that
line 55 reads.

The part file names the form and its exports; line parts carry the capabilities. The part is read
as YAML and composed here with the real line parts of lines 9 to 51, and the kinds come from the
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
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART = NT_PARTS / "nt428_credits.yaml"
LINE_24 = "ca-nt/nt428_credits_subtotal_line_24"
LINE_51 = "ca-nt/nt428_non_refundable_credits_line_51"
AGE_LINE_4 = "ca-nt/worksheet_nt428_age_amount_line_4"
AGE_CLAIMED = "ca-nt/nt428_age_amount_claimed_line_10"
LINE_PARTS = (
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
    "nt428_credits_line_16_claim_check.yaml",
    "nt428_credits_line_17_input.yaml",
    "nt428_credits_line_18.yaml",
    "nt428_credits_line_19.yaml",
    "nt428_credits_line_20.yaml",
    "nt428_credits_line_21.yaml",
    "nt428_credits_line_22.yaml",
    "nt428_credits_line_23.yaml",
    "nt428_credits_line_24.yaml",
    "nt428_credits_line_26_input.yaml",
    "nt428_credits_line_26.yaml",
    "nt428_credits_line_27_input.yaml",
    "nt428_credits_line_28.yaml",
    "nt428_credits_line_29_input.yaml",
    "nt428_credits_line_29.yaml",
    "nt428_credits_line_30_input.yaml",
    "nt428_credits_line_31.yaml",
    "nt428_credits_line_32.yaml",
    "nt428_credits_line_33_input.yaml",
    "nt428_credits_line_34_input.yaml",
    "nt428_credits_line_35_input.yaml",
    "nt428_credits_line_36.yaml",
    "nt428_credits_line_37.yaml",
    "nt428_credits_line_38.yaml",
    "nt428_credits_line_40.yaml",
    "nt428_credits_line_41.yaml",
    "nt428_credits_line_42.yaml",
    "nt428_credits_line_43_input.yaml",
    "nt428_credits_line_44.yaml",
    "nt428_credits_line_45.yaml",
    "nt428_credits_line_47.yaml",
    "nt428_credits_line_48.yaml",
    "nt428_credits_line_49.yaml",
    "nt428_credits_line_50.yaml",
    "nt428_credits_line_51.yaml",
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


def test_the_form_exports_lines_24_and_51_and_the_age_lines_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_24, AGE_LINE_4, AGE_CLAIMED, LINE_51]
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
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )

    assert value(compute(service, salary), LINE_24) == D(line_24)


@pytest.mark.parametrize(
    ("salary", "line_51"),
    [("20000", "1120.22"), ("30000", "1159.10"), ("70000", "1310.46"), ("200000", "1314.26")],
)
def test_the_real_form_part_and_the_line_parts_compose_to_line_51(
    take_home_service: TakeHomeService, salary: str, line_51: str
) -> None:
    service = take_home_service(
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )

    assert value(compute(service, salary), LINE_51) == D(line_51)


def test_a_medical_amount_above_line_41_flows_through_to_line_51(
    take_home_service: TakeHomeService,
) -> None:
    service = take_home_service(
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )
    sheet = compute(service, "20000", {"ca/medical_expenses": "3000.00"})

    # Line 42 is 3,000.00 less 595.05 = 2,404.95; line 45 is 21,391.70; 5.9% of it is 1,262.11.
    assert value(sheet, LINE_51) == D("1262.11")


@pytest.mark.parametrize(
    ("salary", "line_51"), [("20000", "1586.92"), ("30000", "1596.60"), ("70000", "1414.51")]
)
def test_line_51_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService, salary: str, line_51: str
) -> None:
    service = take_home_service(
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )

    assert value(compute(service, salary, birth_year=1950), LINE_51) == D(line_51)
