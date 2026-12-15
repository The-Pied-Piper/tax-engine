"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part A, line 41, as the Quebec take-home manifest
wires it: "If you had a spouse on December 31, 2025, enter $32,240; otherwise, enter $19,890".

The two printed amounts are dataset figures (`ca-qc/schedule_k_line_41_amount`, the 19,890 without a
spouse, and `ca-qc/schedule_k_line_41_with_spouse_amount`, the 32,240), each claimed whole by one
`core/credit_amount` (`tp1_schedule_k_line_41_amounts.yaml`); `core/choose_by_count` on the spouse
answer picks one (`tp1_schedule_k_line_41.yaml`), whatever the salary.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_AMOUNT_LINE_41
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import (
    SPOUSE_FLAG,
    SPOUSE_PARTS,
    partner,
    schedule_k_sheet,
)

EXPORT = "ca-qc/schedule_k_amount_line_41"
AMOUNTS = "tp1_schedule_k_line_41_amounts.yaml"
PART = "tp1_schedule_k_line_41.yaml"
PARTS = (*SPOUSE_PARTS, AMOUNTS, PART)
WITHOUT = "ca-qc/schedule_k_line_41_amount_without_spouse"
WITH = "ca-qc/schedule_k_line_41_amount_with_spouse"


@pytest.mark.parametrize(
    ("salary", "given", "expected"),
    [
        ("70000", (), "19890.00"),
        ("20000", partner("0"), "19890.00"),
        ("200000", partner("1"), "32240.00"),
    ],
)
def test_line_41_is_the_printed_figure_the_spouse_answer_picks(
    take_home_service: TakeHomeService, salary: str, given: Any, expected: str
) -> None:
    sheet = schedule_k_sheet(take_home_service, salary, EXPORT, PARTS, *given)

    assert str(sheet.get(SCHEDULE_K_AMOUNT_LINE_41).value) == expected


def test_the_amounts_part_is_two_credit_amounts_of_the_printed_datasets() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / AMOUNTS).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    assert [(step["name"], step["params"], step["produces"]) for step in part["capabilities"]] == [
        (
            "core/credit_amount",
            {"amount": "ca-qc/schedule_k_line_41_amount"},
            {"output": WITHOUT},
        ),
        (
            "core/credit_amount",
            {"amount": "ca-qc/schedule_k_line_41_with_spouse_amount"},
            {"output": WITH},
        ),
    ]


def test_the_part_is_one_choice_by_the_spouse_answer_with_line_41_on_it() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/choose_by_count"
    assert step["reference"] == "41"
    assert step["consumes"] == {"count": SPOUSE_FLAG, "when_none": WITHOUT, "when_any": WITH}
    assert step["produces"] == {"output": EXPORT}
