"""The Nunavut form `ca-nu/nu428_credits` (Form NU428, CRA 5014-C): its name, its title as printed
and its exports so far: line 25, the credits subtotal that line 26 copies and the lines after it
read, worksheet line 4 of the age amount and line 10 before its printed maximum check (which the
return summary's marginal rate reads), and line 52, the total non-refundable credits that line 56
reads.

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
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    NU428_S2_PARTS,
    compute,
    value,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART = NU_PARTS / "nu428_credits.yaml"
LINE_25 = "ca-nu/nu428_credits_subtotal_line_25"
LINE_52 = "ca-nu/nu428_non_refundable_credits_line_52"
AGE_LINE_4 = "ca-nu/worksheet_nu428_age_amount_line_4"
AGE_CLAIMED = "ca-nu/nu428_age_amount_claimed_line_10"
LINE_PARTS = (
    "nu428_credits_line_9.yaml",
    "nu428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nu428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nu428_credits_line_10.yaml",
    "nu428_credits_line_11.yaml",
    "nu428_credits_line_12.yaml",
    "nu428_credits_line_13.yaml",
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
    "nu428_credits_line_16_claim_check.yaml",
    "nu428_credits_line_17_input.yaml",
    *CHART_PARTS,
    "nu428_credits_line_19.yaml",
    "nu428_credits_line_20.yaml",
    "nu428_credits_line_21.yaml",
    "nu428_credits_line_22.yaml",
    "nu428_credits_line_23.yaml",
    "nu428_credits_line_24.yaml",
    "nu428_credits_line_25.yaml",
    "nu428_credits_line_27_input.yaml",
    "nu428_credits_line_27.yaml",
    "nu428_credits_line_28_input.yaml",
    "nu428_credits_line_29.yaml",
    "nu428_credits_line_30_input.yaml",
    "nu428_credits_line_30.yaml",
    "nu428_credits_line_31_input.yaml",
    "nu428_credits_line_32.yaml",
    "nu428_credits_line_33.yaml",
    "nu428_credits_line_34_input.yaml",
    "nu428_credits_line_35_input.yaml",
    "nu428_credits_line_36.yaml",
    *NU428_S2_PARTS,
    "nu428_credits_line_37.yaml",
    "nu428_credits_line_38.yaml",
    "nu428_credits_line_39.yaml",
    "nu428_credits_line_41.yaml",
    "nu428_credits_line_42.yaml",
    "nu428_credits_line_43.yaml",
    "nu428_credits_line_44.yaml",
    "nu428_credits_line_45.yaml",
    "nu428_credits_line_46.yaml",
    "nu428_credits_line_48.yaml",
    "nu428_credits_line_49.yaml",
    "nu428_credits_line_50.yaml",
    "nu428_credits_line_51.yaml",
    "nu428_credits_line_52.yaml",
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


def test_the_form_exports_lines_25_and_52_and_the_age_lines_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["exports"] == [LINE_25, AGE_LINE_4, AGE_CLAIMED, LINE_52]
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
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )

    assert value(compute(service, salary), LINE_25) == D(line_25)


@pytest.mark.parametrize(
    ("salary", "line_52"),
    [("20000", "816.75"), ("30000", "843.11"), ("70000", "945.73"), ("200000", "948.30")],
)
def test_the_real_form_part_and_the_line_parts_compose_to_line_52(
    take_home_service: TakeHomeService, salary: str, line_52: str
) -> None:
    service = take_home_service(
        HEADER,
        PART.read_text(encoding="utf-8"),
        *FEDERAL_PARTS,
        *form_part_names("schedule_9"),
        *LINE_PARTS,
    )

    assert value(compute(service, salary), LINE_52) == D(line_52)
