"""NU428 (2025) line 55, line 53 plus line 54, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 55: Line 53 plus line 54 =". Line 53 is a copy of
line 8 and has no step, so the sum reads line 8. Line 54 is an optional input a salary-only filer
leaves blank, read as 0, so line 55 is line 8: 793.40 at $20,000, 1,189.40 at $30,000, 3,212.24 at
$70,000 and 14,600.00 at $200,000. With a line 54 of 100.10 at $20,000 the sum is 893.50. The form
prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 55 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nu.catalog import NU428_TAX_LINE_55
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_55,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_55.yaml"
PARTS = CHAIN_55
OUTPUT = "ca-nu/nu428_tax_line_55"
CASES = [
    ("20000", {}, {"ca-nu/nu428_tax_line_55": "793.40"}),
    ("30000", {}, {"ca-nu/nu428_tax_line_55": "1189.40"}),
    ("70000", {}, {"ca-nu/nu428_tax_line_55": "3212.24"}),
    ("200000", {}, {"ca-nu/nu428_tax_line_55": "14600.00"}),
    (
        "20000",
        {"ca-nu/nu428_tax_on_split_income_line_54": "100.10"},
        {"ca-nu/nu428_tax_line_55": "893.50"},
    ),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: dict[str, str],
) -> None:
    sheet = _sheet(take_home_service, salary, given)

    for identifier, amount in expected.items():
        assert value(sheet, identifier) == D(amount)


def test_the_trace_is_one_sum_with_the_blank_parts_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = nunavut_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-nu/nu428_tax_on_taxable_income_line_8", D("1189.40")),
        ("ca-nu/nu428_tax_on_split_income_line_54", D("0")),
    ]
    assert line.total == D("1189.40")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "55",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nu/nu428_tax_on_taxable_income_line_8",
                    "ca-nu/nu428_tax_on_split_income_line_54",
                ]
            },
            "blank": {
                "ca-nu/nu428_tax_on_split_income_line_54": "0",
            },
            "produces": {"output": "ca-nu/nu428_tax_line_55"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_TAX_LINE_55
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
