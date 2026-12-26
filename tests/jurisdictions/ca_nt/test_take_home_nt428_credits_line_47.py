"""NT428 (2025) line 47, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 47 and line 58840: Line 45 multiplied by the
percentage from line 46 =". One core/apply_rate step; the printed rate is a dataset figure.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_CREDITS_AT_RATE_LINE_47
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_credits_at_rate_line_47"
PART_NAME = "nt428_credits_line_47.yaml"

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
    "nt428_credits_line_45.yaml",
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


BASE = "ca-nt/nt428_credits_total_line_45"
RATE = "ca-nt/credit_rate"


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "1120.22"), ("30000", "1159.10"), ("70000", "1310.46"), ("200000", "1314.26")],
)
def test_line_47_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_a_medical_amount_above_line_41_flows_through_line_45_into_line_47(
    take_home_service: TakeHomeService,
) -> None:
    # By hand: line 45 is 18,986.75 plus 2,404.95 = 21,391.70; 5.9% of it is 1,262.1103.
    sheet = _sheet(take_home_service, "20000", {"ca/medical_expenses": "3000.00"})

    assert value(sheet, IDENTIFIER) == D("1262.11")


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "1586.92"), ("30000", "1596.60"), ("70000", "1414.51")],
)
def test_line_47_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary, birth_year=1950), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_apply_rate_step_over_the_base() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/apply_rate",
        "reference": "47",
        "unit": "ca/cad",
        "params": {"rate": RATE},
        "consumes": {"base": BASE},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_CREDITS_AT_RATE_LINE_47
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
