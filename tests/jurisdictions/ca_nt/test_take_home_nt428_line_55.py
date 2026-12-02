"""NT428 (2025) line 55, a copy of line 51 read across the forms, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 55: Northwest Territories non-refundable tax
credits from line 51". Line 51 sits on the other form `ca-nt/nt428_credits`, so the one step is
core/record_total over that form's line 51 export, as `ca-nu/nu428_line_56` does. Line 55 equals
line 51 at every salary: 1,120.22 at $20,000, 1,159.10 at $30,000, 1,310.46 at $70,000 and 1,314.26
at $200,000.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 55 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_NON_REFUNDABLE_CREDITS_LINE_55
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_55,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_55.yaml"
PARTS = CHAIN_55
OUTPUT = "ca-nt/nt428_non_refundable_credits_line_55"
EXTRA_EXPORTS = ("ca-nt/nt428_tax_line_54",)
CASES = [
    ("20000", "1120.22"),
    ("30000", "1159.10"),
    ("70000", "1310.46"),
    ("200000", "1314.26"),
]


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_55_is_line_51_read_across_the_forms(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    service = take_home_service(HEADER, form(OUTPUT, *EXTRA_EXPORTS), *PARTS)
    sheet = compute(service, salary)

    assert value(sheet, OUTPUT) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_one_titled_record_total_over_the_credits_form_line_51_export() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Northwest Territories non-refundable tax credits from line 51",
        "reference": "55",
        "unit": "ca/cad",
        "consumes": {"records": "ca-nt/nt428_credits.nt428_non_refundable_credits_line_51"},
        "produces": {"output": OUTPUT},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_NON_REFUNDABLE_CREDITS_LINE_55
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
