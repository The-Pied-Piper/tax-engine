"""NT428 (2025) line 18, add lines 9, 10, 13, 16 and 17, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 18: Add lines 9, 10, 13, 16, and 17." Line 9 is
the basic personal amount (17,842.00). Line 10 is the age amount, 0.00 for a filer born in 1961 or
later (or with no year of birth); lines 13, 16 and 17 are optional inputs a salary-only filer
leaves blank, so the sum reads each blank as 0 and line 18 is 17,842.00 at every salary. The form
prints no label for line 18, so the step has no title.

The test builds the engine over the real parts of line 9, of line 10, of the three inputs and of
line 18 (and the T1 employment income form that owns the salary), through the shared
`take_home_service` fixture, under a test-local header and form declaration. Figures
hand-computed: 17,842.00 alone; with the three optional lines given as 1,000.10, 2,000.20 and
3,000.30 the sum is 17,842.00 + 6,000.60 = 23,842.60; born 1950 at $20,000 the age amount is
8,727.00, so 26,569.00.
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
from tax_engine.jurisdictions.ca_nt.catalog import NT428_CREDITS_SUBTOTAL_LINE_18
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_credits_subtotal_line_18"
PART_NAME = "nt428_credits_line_18.yaml"

LINES = [
    "ca-nt/basic_personal_amount",
    "ca-nt/nt428_age_amount_line_10",
    "ca-nt/nt428_spouse_or_common_law_partner_amount_line_13",
    "ca-nt/nt428_eligible_dependant_amount_line_16",
    "ca-nt/nt428_infirm_dependants_amount_line_17",
]
OPTIONAL_LINES = LINES[2:]
PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_13_input.yaml",
    "nt428_credits_line_16_input.yaml",
    "nt428_credits_line_17_input.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str] | None = None,
    birth_year: int | None = None,
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given, birth_year)


@pytest.mark.parametrize("salary", ["20000", "30000", "70000", "200000"])
def test_line_18_is_line_9_alone_at_every_salary(
    take_home_service: TakeHomeService, salary: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D("17842.00")


@pytest.mark.parametrize("line", OPTIONAL_LINES)
def test_line_18_adds_each_optional_line_when_it_is_given(
    take_home_service: TakeHomeService, line: str
) -> None:
    sheet = _sheet(take_home_service, "20000", {line: "1234.56"})

    assert value(sheet, IDENTIFIER) == D("19076.56")


def test_a_spouse_claim_typed_in_line_13_flows_into_line_18(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {OPTIONAL_LINES[0]: "17842.00"})

    assert value(sheet, IDENTIFIER) == D("35684.00")


def test_a_dependant_claim_typed_in_line_16_flows_into_line_18(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {OPTIONAL_LINES[1]: "17842.00"})

    assert value(sheet, IDENTIFIER) == D("35684.00")


def test_line_18_adds_every_line_together(take_home_service: TakeHomeService) -> None:
    given = dict(zip(OPTIONAL_LINES, ["1000.10", "2000.20", "3000.30"], strict=True))

    assert value(_sheet(take_home_service, "20000", given), IDENTIFIER) == D("23842.60")


def test_line_18_adds_the_age_amount_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", birth_year=1950)

    assert value(sheet, LINES[1]) == D("8727.00")
    assert value(sheet, IDENTIFIER) == D("26569.00")


def test_the_trace_is_one_sum_of_the_five_lines_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {LINES[2]: "100.00"})
    kinds = northwest_territories_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("17842.00")),
        (LINES[1], D("0")),
        (LINES[2], D("100.00")),
        (LINES[3], D("0")),
        (LINES[4], D("0")),
    ]
    assert line.total == D("17942.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_lines_9_10_13_16_and_17() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "18",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": dict.fromkeys(LINES[1:], "0"),
        "produces": {"output": IDENTIFIER},
    }


def test_line_9_has_no_blank_mapping() -> None:
    (step,) = _part()["capabilities"]

    assert LINES[0] not in step["blank"]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_CREDITS_SUBTOTAL_LINE_18
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
