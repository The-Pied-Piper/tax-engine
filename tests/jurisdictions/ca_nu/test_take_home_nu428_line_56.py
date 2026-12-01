"""NU428 (2025) line 56, a copy of line 52 read across the forms, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 56: Nunavut non-refundable tax credits from line
52". Line 52 sits on the other form `ca-nu/nu428_credits`, so the one step is core/record_total over
that form's line 52 export, as `ca-nl/nl428_line_66` does. Line 56 equals line 52 at every salary:
816.75 at $20,000, 843.11 at $30,000, 945.73 at $70,000 and 948.30 at $200,000.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 56 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nu.catalog import NU428_NON_REFUNDABLE_CREDITS_LINE_56
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_56,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_56.yaml"
PARTS = CHAIN_56
OUTPUT = "ca-nu/nu428_non_refundable_credits_line_56"
EXTRA_EXPORTS = ("ca-nu/nu428_tax_line_55",)
CASES = [
    ("20000", "816.75"),
    ("30000", "843.11"),
    ("70000", "945.73"),
    ("200000", "948.30"),
]


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_56_is_line_52_read_across_the_forms(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    service = take_home_service(HEADER, form(OUTPUT, *EXTRA_EXPORTS), *PARTS)
    sheet = compute(service, salary)

    assert value(sheet, OUTPUT) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_one_titled_record_total_over_the_credits_form_line_52_export() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Nunavut non-refundable tax credits from line 52",
        "reference": "56",
        "unit": "ca/cad",
        "consumes": {"records": "ca-nu/nu428_credits.nu428_non_refundable_credits_line_52"},
        "produces": {"output": OUTPUT},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_NON_REFUNDABLE_CREDITS_LINE_56
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
