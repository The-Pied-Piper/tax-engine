"""NT428 (2025) line 66, line 63 minus line 65, not below 0, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 66: Line 63 minus line 65 (if negative, enter "0")
Enter this amount on line 42800 of your return. Northwest Territories tax =". Line 65 is an optional
credit a salary-only filer leaves blank, read as 0, so line 66 is line 63: 50.05 / 595.27 / 3,249.33
/ 18,364.45 at $20,000 / $30,000 / $70,000 / $200,000. At $70,000 the unrounded figure is
3,249.3194; the form rounds each printed line, so the line is 3,249.33 (the fully unrounded figure
would print 3,249.32). With a line 65 of 100.00 at $30,000 the line is 495.27; with the printed
maximum of 500.00 it is 95.27; at $20,000 with 500.00 or 50.05 it floors at 0.00; at $70,000 with
500.00 it is 2,749.33. Born in 1950 the line is 0.00 / 173.40 / 3,202.47 at $20,000 / $30,000 /
$70,000, the first because line 59 floors at 0.00. The step is titled "Northwest Territories tax",
as the form prints it.

The test builds the engine over the real federal parts, the real credit lines, the real lines 1 to 8
and the real parts of lines 53 to 66 through the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SubtractedNotBelowZeroLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_NORTHWEST_TERRITORIES_TAX_LINE_66
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import (
    CHAIN_66,
    HEADER,
    compute,
    form,
    value,
)
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
PART_NAME = "nt428_line_66.yaml"
PARTS = CHAIN_66
OUTPUT = "ca-nt/nt428_northwest_territories_tax_line_66"
CASES = [
    ("20000", {}, {"ca-nt/nt428_northwest_territories_tax_line_66": "50.05"}),
    ("30000", {}, {"ca-nt/nt428_northwest_territories_tax_line_66": "595.27"}),
    ("70000", {}, {"ca-nt/nt428_northwest_territories_tax_line_66": "3249.33"}),
    ("200000", {}, {"ca-nt/nt428_northwest_territories_tax_line_66": "18364.45"}),
    (
        "30000",
        {"ca-nt/nt428_political_contribution_tax_credit_claimed_line_65": "100"},
        {"ca-nt/nt428_northwest_territories_tax_line_66": "495.27"},
    ),
    (
        "30000",
        {"ca-nt/nt428_political_contribution_tax_credit_claimed_line_65": "500"},
        {"ca-nt/nt428_northwest_territories_tax_line_66": "95.27"},
    ),
    (
        "20000",
        {"ca-nt/nt428_political_contribution_tax_credit_claimed_line_65": "500"},
        {"ca-nt/nt428_northwest_territories_tax_line_66": "0.00"},
    ),
    (
        "20000",
        {"ca-nt/nt428_political_contribution_tax_credit_claimed_line_65": "50.05"},
        {"ca-nt/nt428_northwest_territories_tax_line_66": "0.00"},
    ),
    (
        "70000",
        {"ca-nt/nt428_political_contribution_tax_credit_claimed_line_65": "500"},
        {"ca-nt/nt428_northwest_territories_tax_line_66": "2749.33"},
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
    kinds = northwest_territories_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SubtractedNotBelowZeroLine) and t.output is kinds.kind(OUTPUT)
    ]
    assert line.minuend.identifier == "ca-nt/nt428_tax_line_63"
    assert line.minuend_amount == D("595.27")
    assert line.subtrahend.identifier == "ca-nt/nt428_political_contribution_tax_credit_line_65"
    assert line.subtrahend_amount == D("0")
    assert line.result == D("595.27")


def test_born_in_1950_line_59_floors_at_0_and_so_does_the_line(
    take_home_service: TakeHomeService,
) -> None:
    service = take_home_service(HEADER, form(OUTPUT, "ca-nt/nt428_tax_line_59"), *PARTS)

    sheet = compute(service, "20000", None, 1950)

    assert value(sheet, "ca-nt/nt428_tax_line_59") == D("0.00")
    assert value(sheet, OUTPUT) == D("0.00")


@pytest.mark.parametrize(("salary", "expected"), [("30000", "173.40"), ("70000", "3202.47")])
def test_born_in_1950_the_line_is_the_tax_less_the_larger_credits(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    service = take_home_service(HEADER, form(OUTPUT), *PARTS)

    assert value(compute(service, salary, None, 1950), OUTPUT) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "title": "Northwest Territories tax",
            "reference": "66",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nt/cent_rounding"},
            "consumes": {
                "amount": "ca-nt/nt428_tax_line_63",
                "less": "ca-nt/nt428_political_contribution_tax_credit_line_65",
            },
            "blank": {"less": "0"},
            "produces": {"output": "ca-nt/nt428_northwest_territories_tax_line_66"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(OUTPUT)

    assert kind is NT428_NORTHWEST_TERRITORIES_TAX_LINE_66
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
