"""NU428 (2025) line 66, line 64 minus line 65, not below 0, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 66: Line 64 minus line 65 (if negative, enter "0")
Enter this amount on line 42800 of your return. Nunavut tax =". Line 65 is an optional claim a
salary-only filer leaves blank, read as 0, so line 66 is line 64: 0.00 / 346.29 / 2,266.51 /
13,651.70 at $20,000 / $30,000 / $70,000 / $200,000. At $200,000 the unrounded figure is
13,651.6918; the form rounds each printed line, so the line is 13,651.70. With a line 65 of 100.00
at $30,000 the line is 246.29; with 346.29 or the printed claim of 722.00 it floors at 0.00; at
$70,000 with 722.00 it is 1,544.51. The form prints no title for the line, so the step is untitled.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 66 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_nu.catalog import NU428_NUNAVUT_TAX_LINE_66
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import (
    CHAIN_66,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
PART_NAME = "nu428_line_66.yaml"
PARTS = CHAIN_66
OUTPUT = "ca-nu/nu428_nunavut_tax_line_66"
CASES = [
    ("20000", {}, {"ca-nu/nu428_nunavut_tax_line_66": "0.00"}),
    ("30000", {}, {"ca-nu/nu428_nunavut_tax_line_66": "346.29"}),
    ("70000", {}, {"ca-nu/nu428_nunavut_tax_line_66": "2266.51"}),
    ("200000", {}, {"ca-nu/nu428_nunavut_tax_line_66": "13651.70"}),
    (
        "30000",
        {"ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65": "100"},
        {"ca-nu/nu428_nunavut_tax_line_66": "246.29"},
    ),
    (
        "30000",
        {"ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65": "346.29"},
        {"ca-nu/nu428_nunavut_tax_line_66": "0.00"},
    ),
    (
        "30000",
        {"ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65": "722"},
        {"ca-nu/nu428_nunavut_tax_line_66": "0.00"},
    ),
    (
        "70000",
        {"ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65": "722"},
        {"ca-nu/nu428_nunavut_tax_line_66": "1544.51"},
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


def test_the_trace_is_one_floored_subtraction_with_the_blank_line_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = nunavut_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nu/nu428_tax_line_64"
    assert line.minuend_amount == D("346.29")
    assert (
        line.subtrahend.identifier
        == "ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65"
    )
    assert line.subtrahend_amount == D("0")
    assert line.result == D("346.29")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "title": "Nunavut tax",
            "reference": "66",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_tax_line_64",
                "less": "ca-nu/nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65",
            },
            "blank": {"less": "0"},
            "produces": {"output": "ca-nu/nu428_nunavut_tax_line_66"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(OUTPUT)

    assert kind is NU428_NUNAVUT_TAX_LINE_66
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
