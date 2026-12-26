"""YT428 (2025) line 74, line 62 minus line 67, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 74: Line 62 minus line 67 =". No floor is printed
and none is needed (line 67 is never above line 62). Line 67 is 0 for a salary-only filer, so line
74 is line 62: 0.00 / 280.59 / 2,619.67 at $20,000 / $30,000 / $70,000. With
a line 63 of 100.00 at $30,000 line 67 is 100.00 and the line is 180.59. The form prints no title.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_74
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_74, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_74.yaml"
PARTS = CHAIN_74
OUTPUT = "ca-yt/yt428_tax_line_74"
CASES: list[tuple[str, dict[str, str], str]] = [
    ("20000", {}, "0.00"),
    ("30000", {}, "280.59"),
    ("70000", {}, "2619.67"),
    ("30000", {"ca-yt/yt428_business_investment_tax_credit_line_63": "100.00"}, "180.59"),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS, other_forms=(S2,))
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: str,
) -> None:
    assert value(_sheet(take_home_service, salary, given), OUTPUT) == D(expected)


def test_the_trace_is_one_subtraction_with_the_blank_credit_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SubtractedLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-yt/yt428_tax_line_62"
    assert line.minuend_amount == D("280.59")
    assert line.subtrahend.identifier == "ca-yt/yt428_business_investment_tax_credit_line_67"
    assert line.subtrahend_amount == D("0")
    assert line.result == D("280.59")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/subtract",
            "reference": "74",
            "unit": "ca/cad",
            "params": {"rounding": "ca-yt/cent_rounding"},
            "consumes": {
                "amount": "ca-yt/yt428_tax_line_62",
                "less": "ca-yt/yt428_business_investment_tax_credit_line_67",
            },
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kind_is_a_registered_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(OUTPUT)

    assert kind is YT428_TAX_LINE_74
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
