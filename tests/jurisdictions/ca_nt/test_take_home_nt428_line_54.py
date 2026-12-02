"""NT428 (2025) line 54, line 52 plus line 53, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 54: Line 52 plus line 53 =". Line 52 is a copy of
line 8 and has no step, so the sum reads line 8. Line 53 is an optional input a salary-only filer
leaves blank, read as 0, so line 54 is line 8: 1,170.27 at $20,000, 1,754.37 at $30,000, 4,559.79 at
$70,000 and 19,678.71 at $200,000. With a line 53 of 100.10 at $20,000 the sum is 1,270.37. The form
prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 and 54 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_TAX_LINE_54
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_54,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_54.yaml"
PARTS = CHAIN_54
OUTPUT = "ca-nt/nt428_tax_line_54"
CASES = [
    ("20000", {}, {"ca-nt/nt428_tax_line_54": "1170.27"}),
    ("30000", {}, {"ca-nt/nt428_tax_line_54": "1754.37"}),
    ("70000", {}, {"ca-nt/nt428_tax_line_54": "4559.79"}),
    ("200000", {}, {"ca-nt/nt428_tax_line_54": "19678.71"}),
    (
        "20000",
        {"ca-nt/nt428_tax_on_split_income_line_53": "100.10"},
        {"ca-nt/nt428_tax_line_54": "1270.37"},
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
    kinds = northwest_territories_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-nt/nt428_tax_on_taxable_income_line_8", D("1754.37")),
        ("ca-nt/nt428_tax_on_split_income_line_53", D("0")),
    ]
    assert line.total == D("1754.37")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "54",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nt/nt428_tax_on_taxable_income_line_8",
                    "ca-nt/nt428_tax_on_split_income_line_53",
                ]
            },
            "blank": {
                "ca-nt/nt428_tax_on_split_income_line_53": "0",
            },
            "produces": {"output": "ca-nt/nt428_tax_line_54"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_TAX_LINE_54
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
