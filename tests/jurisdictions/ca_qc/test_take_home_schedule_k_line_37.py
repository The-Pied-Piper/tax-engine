"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part A, line 37: "Amount from line 275 of your
spouse's return (spouse on December 31, 2025)".

It is the partner's net income, the figure Schedule 5 line 4 asks for (already counted only with the
spouse answer), so line 37 reads Schedule 5's export, as Schedule B line 12 does, and never asks
again. It is signed, and a request that gives no figure reads as 0.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import line_value, partner, schedule_k_sheet

LINE_37 = "ca-qc/schedule_k_spouse_net_income_line_37"
PART = "tp1_schedule_k_line_37.yaml"


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (partner("1", "5000.50"), "5000.50"),
        (partner("1", "-500"), "0"),
        (partner("0", "5000.50"), "0"),
        ((), "0"),
    ],
)
def test_line_37_is_the_partner_net_income_only_with_a_spouse_and_0_when_left_out(
    take_home_service: TakeHomeService, given: Any, expected: str
) -> None:
    sheet = schedule_k_sheet(take_home_service, "70000", LINE_37, (PART,), *given)

    assert Decimal(line_value(sheet, LINE_37)) == Decimal(expected)


def test_the_part_is_a_record_total_of_schedule_5_line_4_then_a_floor_at_zero() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    entered, floor = part["capabilities"]
    assert entered == {
        "name": "core/record_total",
        "unit": "ca/cad",
        "consumes": {"records": "ca/schedule_5.spouse_net_income_line_4_if_spouse"},
        "blank": {"records": {"ca/spouse_net_income_line_4_if_spouse": "0"}},
        "produces": {"output": "ca-qc/schedule_k_spouse_net_income_entered_line_37"},
    }
    assert floor == {
        "name": "core/sum_not_below_zero",
        "reference": "37",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {"parts": ["ca-qc/schedule_k_spouse_net_income_entered_line_37"]},
        "produces": {"output": LINE_37},
    }
