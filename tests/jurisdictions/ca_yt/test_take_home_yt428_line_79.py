"""YT428 (2025) line 79, the Yukon tax: line 76 minus line 78, not below 0, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 79: Line 76 minus line 78 (if negative, enter
"0") Enter this amount on line 42800 of your return. Yukon tax =". Line 78 is blank for a
salary-only filer, read as 0, so the line is 0.00 / 280.59 / 2,619.67 at $20,000 / $30,000 /
$70,000. With a line 78 of 100.00 at $30,000 it is 180.59; with the
printed maximum of 650.00 it floors at 0.00; at $70,000 with 650.00 it is 1,969.67; with a line 75
of 300.00 and a line 78 of 100.00 at $30,000 line 76 is negative and the line floors at 0.00. The
step is titled "Yukon tax", as the form prints it."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_YUKON_TAX_LINE_79
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_79, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_79.yaml"
PARTS = CHAIN_79
OUTPUT = "ca-yt/yt428_yukon_tax_line_79"
L75 = "ca-yt/yt428_first_nations_income_tax_credit_line_75"
L78 = "ca-yt/yt428_political_contribution_tax_credit_claimed_line_78"
CASES: list[tuple[str, dict[str, str], str]] = [
    ("20000", {}, "0.00"),
    ("30000", {}, "280.59"),
    ("70000", {}, "2619.67"),
    ("30000", {L78: "100.00"}, "180.59"),
    ("30000", {L78: "650.00"}, "0.00"),
    ("70000", {L78: "650.00"}, "1969.67"),
    ("30000", {L75: "300.00", L78: "100.00"}, "0.00"),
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


def test_the_trace_is_one_floored_subtraction_with_the_blank_line_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-yt/yt428_tax_line_76"
    assert line.minuend_amount == D("280.59")
    assert line.subtrahend.identifier == "ca-yt/yt428_political_contribution_tax_credit_line_78"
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
            "name": "core/subtract_not_below_zero",
            "title": "Yukon tax",
            "reference": "79",
            "unit": "ca/cad",
            "params": {"rounding": "ca-yt/cent_rounding"},
            "consumes": {
                "amount": "ca-yt/yt428_tax_line_76",
                "less": "ca-yt/yt428_political_contribution_tax_credit_line_78",
            },
            "blank": {"less": "0"},
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kind_is_a_registered_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(OUTPUT)

    assert kind is YT428_YUKON_TAX_LINE_79
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
