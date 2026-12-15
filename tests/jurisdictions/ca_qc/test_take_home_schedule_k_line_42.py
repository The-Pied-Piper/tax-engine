"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part A, line 42, as the Quebec take-home manifest
wires it. Printed as "If you had a spouse on December 31, 2025, and you had a dependent child (see
line 447 in the guide for the definition), enter $4,220. If you had more than one dependent child,
enter $8,120."

The printed amounts are dataset figures (`ca-qc/schedule_k_line_42_one_child_amount` and
`ca-qc/schedule_k_line_42_more_than_one_child_amount`), each claimed whole by one
`core/credit_amount` (`tp1_schedule_k_line_42_amounts.yaml`). The two questions about the children
are the ones line 44 asks (`tp1_schedule_k_line_44.yaml`, the same dependent children input), so
line 42 reads those counts: `core/choose_by_count` picks the 8,120 or the 4,220, `core/times_count`
makes it 0 without a dependent child, and a second `core/times_count` by the spouse answer makes it
0 without a spouse, as Schedule P line 49 counts its spouse column. The expected figures are the
printed amounts.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_DEPENDENT_CHILDREN_LINE_44
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import (
    SPOUSE_FLAG,
    SPOUSE_PARTS,
    line_value,
    partner,
    schedule_k_sheet,
)

EXPORT = "ca-qc/schedule_k_amount_line_42"
AMOUNTS = "tp1_schedule_k_line_42_amounts.yaml"
PART = "tp1_schedule_k_line_42.yaml"
# A form holds no output nothing reads, so line 44 (the part reads its counts) is exported too.
EXPORTS = (EXPORT, "ca-qc/schedule_k_amount_line_44")
PARTS = (
    *SPOUSE_PARTS,
    "tp1_schedule_k_line_44_input.yaml",
    "tp1_schedule_k_line_44_amounts.yaml",
    "tp1_schedule_k_line_44.yaml",
    AMOUNTS,
    PART,
)


@pytest.mark.parametrize(
    ("spouse", "children", "expected"),
    [
        ("1", None, "0.00"),
        ("1", "1", "4220.00"),
        ("1", "2", "8120.00"),
        ("0", "2", "0.00"),
    ],
)
def test_line_42_is_the_printed_amount_for_a_spouse_and_the_number_of_dependent_children(
    take_home_service: TakeHomeService, spouse: str, children: str | None, expected: str
) -> None:
    given: tuple[Any, ...] = partner(spouse)
    if children is not None:
        given = (*given, (SCHEDULE_K_DEPENDENT_CHILDREN_LINE_44, children))
    sheet = schedule_k_sheet(take_home_service, "70000", EXPORTS, PARTS, *given)

    assert line_value(sheet, EXPORT) == expected


def test_the_amounts_part_is_two_credit_amounts_of_the_printed_datasets() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / AMOUNTS).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    assert [(step["name"], step["params"], step["produces"]) for step in part["capabilities"]] == [
        (
            "core/credit_amount",
            {"amount": "ca-qc/schedule_k_line_42_one_child_amount"},
            {"output": "ca-qc/schedule_k_line_42_one_child_amount"},
        ),
        (
            "core/credit_amount",
            {"amount": "ca-qc/schedule_k_line_42_more_than_one_child_amount"},
            {"output": "ca-qc/schedule_k_line_42_more_than_one_child_amount"},
        ),
    ]


def test_the_part_is_a_choice_by_the_children_then_two_counts_with_line_42_on_the_last() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    choice, entered, gated = part["capabilities"]
    assert [step["name"] for step in (choice, entered, gated)] == [
        "core/choose_by_count",
        "core/times_count",
        "core/times_count",
    ]
    assert [step.get("reference") for step in (choice, entered, gated)] == [None, None, "42"]
    assert choice["consumes"] == {
        "count": "ca-qc/schedule_k_more_than_one_dependent_child_line_44",
        "when_none": "ca-qc/schedule_k_line_42_one_child_amount",
        "when_any": "ca-qc/schedule_k_line_42_more_than_one_child_amount",
    }
    assert choice["produces"] == {"output": "ca-qc/schedule_k_line_42_amount_for_the_children"}
    assert entered["consumes"] == {
        "amount": "ca-qc/schedule_k_line_42_amount_for_the_children",
        "count": "ca-qc/schedule_k_had_dependent_child_line_44",
    }
    assert entered["produces"] == {"output": "ca-qc/schedule_k_amount_entered_line_42"}
    assert gated["consumes"] == {
        "amount": "ca-qc/schedule_k_amount_entered_line_42",
        "count": SPOUSE_FLAG,
    }
    assert gated["produces"] == {"output": EXPORT}
    assert entered["params"] == gated["params"] == {"rounding": "ca-qc/cent_rounding"}
