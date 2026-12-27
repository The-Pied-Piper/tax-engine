"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part A, line 40, as the Quebec take-home manifest
wires it. Printed as "Add lines 36 and 37".

`core/sum` of line 36 (line 275 of the return) and line 37 (the partner's net income, 0 without a
spouse), rounded half-up to the cent by `ca-qc/cent_rounding`. It is signed: a partner's net income
loss takes the sum below 0, and line 48 then enters 0. The expected figures are hand-computed from
the printed lines, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import line_value, partner, schedule_k_sheet

LINE_40 = "ca-qc/schedule_k_total_line_40"
PART = "tp1_schedule_k_line_40.yaml"
PARTS = ("tp1_schedule_k_line_36.yaml", "tp1_schedule_k_line_37.yaml", PART)


@pytest.mark.parametrize(
    ("salary", "given", "expected"),
    [
        # Line 275 is 67,915.00 at $70,000 and 18,635.00 at $20,000.
        ("70000", (), "67915.00"),
        ("70000", partner("1", "5000.25"), "72915.25"),
        # A partner's loss gives a line 275 of 0, so line 37 adds nothing.
        ("20000", partner("1", "-30000"), "18635.00"),
    ],
)
def test_line_40_adds_the_partner_net_income_to_line_36(
    take_home_service: TakeHomeService, salary: str, given: Any, expected: str
) -> None:
    sheet = schedule_k_sheet(take_home_service, salary, LINE_40, PARTS, *given)

    assert line_value(sheet, LINE_40) == expected


def test_the_part_is_one_sum_of_lines_36_and_37() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/sum"
    assert step["reference"] == "40"
    assert step["unit"] == "ca/cad"
    assert step["params"] == {"rounding": "ca-qc/cent_rounding"}
    assert step["consumes"] == {
        "parts": [
            "ca-qc/schedule_k_net_income_line_36",
            "ca-qc/schedule_k_spouse_net_income_line_37_not_below_zero",
        ]
    }
    assert "blank" not in step
    assert step["produces"] == {"output": LINE_40}
