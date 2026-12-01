"""YT428 (2025) line 48, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 48 and line 58969: Line 46 plus line 47 =". One
core/sum over `yt428_donations_credit_at_rate_line_46`, `yt428_donations_credit_at_rate_line_47`.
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_DONATIONS_AND_GIFTS_CREDIT_LINE_48
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_donations_and_gifts_credit_line_48"
PART_NAME = "yt428_credits_line_48.yaml"

PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_9"),
    "yt428_credits_line_46.yaml",
    "yt428_credits_line_47.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


LINES = [
    "ca-yt/yt428_donations_credit_at_rate_line_46",
    "ca-yt/yt428_donations_credit_at_rate_line_47",
]


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00")],
)
def test_line_48_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_48_adds_the_parts_given_together(take_home_service: TakeHomeService) -> None:
    given: dict[str, str] = {}
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, IDENTIFIER) == D("0.00")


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
        (LINES[0], D("0.00")),
        (LINES[1], D("0.00")),
    ]
    assert line.total == D("0.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_the_parts() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "48",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_DONATIONS_AND_GIFTS_CREDIT_LINE_48
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
