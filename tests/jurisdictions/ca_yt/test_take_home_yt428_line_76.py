"""YT428 (2025) line 76, line 74 minus line 75, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 76: Line 74 minus line 75 =". Line 75, the Yukon
First Nations income tax credit, is an optional input a salary-only filer leaves blank, read as 0,
so line 76 is line 74: 0.00 / 280.59 / 2,619.67 at $20,000 / $30,000 / $70,000. No floor is
printed: with a line 75 of 100.00 at $30,000 it is 180.59, and with 300.00 it is -19.41 (line 79
is the line that floors). The form prints no title.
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_76
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_76, HEADER, compute, form, value

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_76.yaml"
PARTS = CHAIN_76
OUTPUT = "ca-yt/yt428_tax_line_76"
L75 = "ca-yt/yt428_first_nations_income_tax_credit_line_75"
CASES: list[tuple[str, dict[str, str], str]] = [
    ("20000", {}, "0.00"),
    ("30000", {}, "280.59"),
    ("70000", {}, "2619.67"),
    ("30000", {L75: "100.00"}, "180.59"),
    ("30000", {L75: "300.00"}, "-19.41"),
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


def test_the_trace_is_one_subtraction_with_the_blank_line_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SubtractedLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-yt/yt428_tax_line_74"
    assert line.minuend_amount == D("280.59")
    assert line.subtrahend.identifier == "ca-yt/yt428_first_nations_income_tax_credit_line_75"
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
            "reference": "76",
            "unit": "ca/cad",
            "params": {"rounding": "ca-yt/cent_rounding"},
            "consumes": {
                "amount": "ca-yt/yt428_tax_line_74",
                "less": "ca-yt/yt428_first_nations_income_tax_credit_line_75",
            },
            "blank": {"less": "0"},
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kind_is_a_registered_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(OUTPUT)

    assert kind is YT428_TAX_LINE_76
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    # No floor is printed, so the kind may hold a negative amount (see the -19.41 case).
