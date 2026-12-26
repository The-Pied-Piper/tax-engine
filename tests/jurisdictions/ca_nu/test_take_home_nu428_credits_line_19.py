"""NU428 (2025) line 19, add lines 9, 10, 13 and 16 to 18, from the salary alone, real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 19: Add lines 9, 10, 13, and 16 to 18. = ^". Line
9 is the basic personal amount (19,274.00). Line 13 is blank without a partner net income, and
line 16 and line 17 are blank for a salary-only filer, and line 18 is 0.00 with no child listed,
so the sum reads each blank as 0 and line 19 is 19,274.00 at every salary. The form prints no
label for line 19, so the step has no title.

The test builds the engine over the real parts of line 9, of lines 11 to 16, of the line 17
input, of the chart and line 18 and of line 19 (and the T1 employment income form that owns the
salary), through the shared `take_home_service` fixture, under a test-local header and form
declaration. Figures hand-computed: 19,274.00 alone; a partner or dependant net income of 0 adds
line 13 or line 16 of 19,274.00; line 17 given as 3,000.30 adds 3,000.30; two children who count
add line 18 of 2 x 1,200.00 = 2,400.00.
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
from tax_engine.jurisdictions.ca_nu.catalog import NU428_CREDITS_SUBTOTAL_LINE_19
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nu/nu428_credits_subtotal_line_19"
PART_NAME = "nu428_credits_line_19.yaml"

LINES = [
    "ca-nu/basic_personal_amount",
    "ca-nu/nu428_age_amount_line_10",
    "ca-nu/nu428_spouse_or_common_law_partner_amount_line_13",
    "ca-nu/nu428_eligible_dependant_amount_allowed",
    "ca-nu/nu428_infirm_dependants_amount_line_17",
    "ca-nu/nu428_young_children_amount_line_18",
]
OPTIONAL_LINES = LINES[4:5]
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
DEPENDANT_NET_INCOME = "ca/eligible_dependant_net_income_line_4"
PARTS = (
    *FEDERAL_PARTS,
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
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given, born)


@pytest.mark.parametrize("salary", ["20000", "30000", "70000", "200000"])
def test_line_19_is_line_9_alone_at_every_salary(
    take_home_service: TakeHomeService, salary: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D("19274.00")


@pytest.mark.parametrize("line", OPTIONAL_LINES)
def test_line_19_adds_each_optional_line_when_it_is_given(
    take_home_service: TakeHomeService, line: str
) -> None:
    sheet = _sheet(take_home_service, "20000", {line: "1234.56"})

    assert value(sheet, IDENTIFIER) == D("20508.56")


@pytest.mark.parametrize(("partner", "total"), [("0", "38548.00"), ("5000", "33548.00")])
def test_a_partner_net_income_adds_line_13_into_line_19(
    take_home_service: TakeHomeService, partner: str, total: str
) -> None:
    sheet = _sheet(take_home_service, "20000", {PARTNER_NET_INCOME: partner, SPOUSE: "1"})

    assert value(sheet, IDENTIFIER) == D(total)


@pytest.mark.parametrize(("dependant", "total"), [("0", "38548.00"), ("5000", "33548.00")])
def test_a_dependant_net_income_adds_line_16_into_line_19(
    take_home_service: TakeHomeService, dependant: str, total: str
) -> None:
    sheet = _sheet(take_home_service, "20000", {DEPENDANT_NET_INCOME: dependant})

    assert value(sheet, IDENTIFIER) == D(total)


def test_line_19_adds_the_age_amount_when_born_1960_or_earlier(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/birth_year": "1950"})

    assert value(sheet, IDENTIFIER) == D("31577.00")


def test_line_19_adds_every_line_together(take_home_service: TakeHomeService) -> None:
    given = {OPTIONAL_LINES[0]: "3000.30", DEPENDANT_NET_INCOME: "17274"}
    born = ((2025, 6, 15), (2019, 1, 2))

    assert value(_sheet(take_home_service, "20000", given, born), IDENTIFIER) == D("26674.30")


def test_line_19_adds_line_18_for_the_children_who_count(
    take_home_service: TakeHomeService,
) -> None:
    # Born 15 June 2025 and 2 January 2019 count (the second is 5 on 1 January 2025); born
    # 1 January 2019 is already 6. 2 x 1,200.00 = 2,400.00, so 19,274.00 + 2,400.00.
    born = ((2025, 6, 15), (2019, 1, 2), (2019, 1, 1))

    assert value(_sheet(take_home_service, "20000", born=born), IDENTIFIER) == D("21674.00")


def test_the_trace_is_one_sum_of_the_six_lines_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {PARTNER_NET_INCOME: "19174", SPOUSE: "1"})
    kinds = nunavut_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("19274.00")),
        (LINES[1], D("0")),
        (LINES[2], D("100.00")),
        (LINES[3], D("0")),
        (LINES[4], D("0")),
        (LINES[5], D("0")),
    ]
    assert line.total == D("19374.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NU_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_lines_9_10_13_and_16_to_18() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "19",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nu/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": dict.fromkeys(LINES[2:], "0"),
        "produces": {"output": IDENTIFIER},
    }


def test_line_9_has_no_blank_mapping() -> None:
    (step,) = _part()["capabilities"]

    assert LINES[0] not in step["blank"]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = nunavut_kinds().kind(IDENTIFIER)

    assert kind is NU428_CREDITS_SUBTOTAL_LINE_19
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
