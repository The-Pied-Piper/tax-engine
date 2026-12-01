"""YT428 (2025) line 16 from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 16: Add lines 9 to 15. =".
Figures hand-computed from the printed forms.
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
from tax_engine.jurisdictions.ca_yt.catalog import YT428_CREDITS_SUBTOTAL_LINE_16
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_credits_subtotal_line_16"
PART_NAME = "yt428_credits_line_16.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_10_input.yaml",
    "yt428_credits_line_11_input.yaml",
    "yt428_credits_line_12_input.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_16.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "16129.00"), ("30000", "16129.00"), ("70000", "16129.00")],
)
def test_line_16_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_16_adds_an_optional_line_when_it_is_given(take_home_service: TakeHomeService) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca-yt/yt428_age_amount_line_10": "1000.10"})

    assert value(sheet, IDENTIFIER) == D("17129.10")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_step_exactly_as_the_form_prints_it() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/sum",
        "reference": "16",
        "unit": "ca/cad",
        "params": {"rounding": "ca-yt/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-yt/yt428_basic_personal_amount_line_9",
                "ca-yt/yt428_age_amount_line_10",
                "ca-yt/yt428_spouse_or_common_law_partner_amount_line_11",
                "ca-yt/yt428_eligible_dependant_amount_line_12",
                "ca-yt/yt428_caregiver_spouse_or_eligible_dependant_amount_line_13",
                "ca-yt/yt428_caregiver_infirm_dependants_amount_line_14",
                "ca-yt/yt428_caregiver_infirm_children_amount_line_15",
            ]
        },
        "blank": {
            "ca-yt/yt428_age_amount_line_10": "0",
            "ca-yt/yt428_spouse_or_common_law_partner_amount_line_11": "0",
            "ca-yt/yt428_eligible_dependant_amount_line_12": "0",
            "ca-yt/yt428_caregiver_spouse_or_eligible_dependant_amount_line_13": "0",
            "ca-yt/yt428_caregiver_infirm_dependants_amount_line_14": "0",
            "ca-yt/yt428_caregiver_infirm_children_amount_line_15": "0",
        },
        "produces": {"output": "ca-yt/yt428_credits_subtotal_line_16"},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CREDITS_SUBTOTAL_LINE_16
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)


def test_the_trace_is_one_sum_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000")
    kinds = yukon_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [kind.identifier for kind, _ in line.parts] == _part()["capabilities"][0]["consumes"][
        "parts"
    ]
    assert line.total == value(sheet, IDENTIFIER)
