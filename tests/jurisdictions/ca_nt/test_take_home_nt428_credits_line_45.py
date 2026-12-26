"""NT428 (2025) line 45, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 45 and line 58800: Line 36 plus line 44 =". One
core/sum over `nt428_credits_subtotal_line_36`, `nt428_medical_expenses_allowable_line_44`.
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
from tax_engine.jurisdictions.ca_nt.catalog import NT428_CREDITS_TOTAL_LINE_45
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_credits_total_line_45"
PART_NAME = "nt428_credits_line_45.yaml"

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


LINES = ["ca-nt/nt428_credits_subtotal_line_36", "ca-nt/nt428_medical_expenses_allowable_line_44"]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "18986.75"), ("30000", "19645.75"), ("70000", "22211.23"), ("200000", "22275.58")],
)
def test_line_45_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_45_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {"ca-nt/nt428_other_dependants_medical_expenses_line_43": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("19307.84")


def test_a_medical_amount_above_line_41_flows_through_line_44_into_line_45(
    take_home_service: TakeHomeService,
) -> None:
    # By hand: 18,986.75 plus line 44 of 2,404.95 (3,000.00 less 595.05).
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "3000.00"})

    assert value(sheet, IDENTIFIER) == D("21391.70")


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "26897.00"), ("30000", "27061.00"), ("70000", "23974.78")],
)
def test_line_45_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary, birth_year=1950), IDENTIFIER) == D(expected)


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {"ca-nt/nt428_other_dependants_medical_expenses_line_43": "321.09"}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = northwest_territories_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("18986.75")),
        (LINES[1], D("321.09")),
    ]
    assert line.total == D("19307.84")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "45",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_CREDITS_TOTAL_LINE_45
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
