"""NT428 (2025) line 51, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 51 and line 61500: Line 47 plus line 50 Enter
this amount on line 55. Northwest Territories non-refundable tax credits =". One core/sum over
`nt428_credits_at_rate_line_47`, `nt428_donations_and_gifts_credit_line_50`.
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
from tax_engine.jurisdictions.ca_nt.catalog import NT428_NON_REFUNDABLE_CREDITS_LINE_51
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_non_refundable_credits_line_51"
PART_NAME = "nt428_credits_line_51.yaml"

PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
    "nt428_credits_line_16_claim_check.yaml",
    "nt428_credits_line_17_input.yaml",
    "nt428_credits_line_18.yaml",
    "nt428_credits_line_19.yaml",
    "nt428_credits_line_20.yaml",
    "nt428_credits_line_21.yaml",
    "nt428_credits_line_22.yaml",
    "nt428_credits_line_23.yaml",
    "nt428_credits_line_24.yaml",
    *form_part_names("schedule_9"),
    "nt428_credits_line_26_input.yaml",
    "nt428_credits_line_26.yaml",
    "nt428_credits_line_27_input.yaml",
    "nt428_credits_line_28.yaml",
    "nt428_credits_line_29_input.yaml",
    "nt428_credits_line_29.yaml",
    "nt428_credits_line_30_input.yaml",
    "nt428_credits_line_31.yaml",
    "nt428_credits_line_32.yaml",
    "nt428_credits_line_33_input.yaml",
    "nt428_credits_line_34_input.yaml",
    "nt428_credits_line_35_input.yaml",
    "nt428_credits_line_36.yaml",
    "nt428_credits_line_37.yaml",
    "nt428_credits_line_38.yaml",
    "nt428_credits_line_40.yaml",
    "nt428_credits_line_41.yaml",
    "nt428_credits_line_42.yaml",
    "nt428_credits_line_43_input.yaml",
    "nt428_credits_line_44.yaml",
    "nt428_credits_line_45.yaml",
    "nt428_credits_line_47.yaml",
    "nt428_credits_line_48.yaml",
    "nt428_credits_line_49.yaml",
    "nt428_credits_line_50.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = ["ca-nt/nt428_credits_at_rate_line_47", "ca-nt/nt428_donations_and_gifts_credit_line_50"]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "1120.22"), ("30000", "1159.10"), ("70000", "1310.46"), ("200000", "1314.26")],
)
def test_line_51_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_51_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("1120.22")


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = northwest_territories_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("1120.22")),
        (LINES[1], D("0.00")),
    ]
    assert line.total == D("1120.22")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_titled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "title": "Northwest Territories non-refundable tax credits",
        "reference": "51",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_NON_REFUNDABLE_CREDITS_LINE_51
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
