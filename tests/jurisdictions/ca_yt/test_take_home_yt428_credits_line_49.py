"""YT428 (2025) line 49, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 49 and line 61500: Line 45 plus line 48 Enter
this amount on line 53. Yukon non-refundable tax credits =". One core/sum over
`yt428_credits_at_rate_line_45`, `yt428_donations_and_gifts_credit_line_48`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_NON_REFUNDABLE_CREDITS_LINE_49
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import (
    FEDERAL_PARTS,
    HEADER,
    S2,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_non_refundable_credits_line_49"
PART_NAME = "yt428_credits_line_49.yaml"

PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_9"),
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_10.yaml",
    "yt428_credits_line_11.yaml",
    "yt428_credits_line_12.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_16.yaml",
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_24.yaml",
    "yt428_credits_line_25_input.yaml",
    "yt428_credits_line_25.yaml",
    "yt428_credits_line_26_input.yaml",
    "yt428_credits_line_27_input.yaml",
    "yt428_credits_line_28.yaml",
    "yt428_credits_line_30.yaml",
    "yt428_credits_line_31_input.yaml",
    "yt428_credits_line_32_input.yaml",
    "yt428_credits_line_33.yaml",
    "yt428_credits_line_34.yaml",
    "yt428_credits_line_35.yaml",
    "yt428_credits_line_36.yaml",
    "yt428_credits_line_38.yaml",
    "yt428_credits_line_39.yaml",
    "yt428_credits_line_40.yaml",
    "yt428_credits_line_41.yaml",
    "yt428_credits_line_42.yaml",
    "yt428_credits_line_43.yaml",
    "yt428_credits_line_45.yaml",
    "yt428_credits_line_46.yaml",
    "yt428_credits_line_47.yaml",
    "yt428_credits_line_48.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS, other_forms=(S2,))
    return compute(service, salary, given)


LINES = ["ca-yt/yt428_credits_at_rate_line_45", "ca-yt/yt428_donations_and_gifts_credit_line_48"]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "1199.66"), ("30000", "1241.84"), ("70000", "1406.03")],
)
def test_line_49_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_49_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("1199.66")


def test_the_trace_is_one_sum_of_the_parts_in_form_order(
    take_home_service: TakeHomeService,
) -> None:
    given: dict[str, str] = {}
    sheet = _sheet(take_home_service, "20000", given)
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("1199.66")),
        (LINES[1], D("0.00")),
    ]
    assert line.total == D("1199.66")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_titled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "title": "Yukon non-refundable tax credits",
        "reference": "49",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_NON_REFUNDABLE_CREDITS_LINE_49
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
