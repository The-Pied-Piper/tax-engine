"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part A line 12, "Amount from line 275 of your spouse's
return (spouse on December 31, 2025)". It is the spouse's line 275 (`ca-qc/spouse_line_275`, the
input the filer gives, see `test_take_home_schedule_b_spouse_line_275.py`), blank for a filer who
had no spouse on December 31, which the line reads as 0."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_support import schedule_b_sheet

D = Decimal
PART = "schedule_b_line_12.yaml"
IDENTIFIER = "ca-qc/schedule_b_spouse_net_income_line_12"
PARTS = ("schedule_b_line_10.yaml", PART, "schedule_b_line_14.yaml")


@pytest.mark.parametrize(
    ("partner", "expected"), [("0", "0"), ("20000.50", "20000.50"), ("-500", "0")]
)
def test_line_12_is_the_spouse_line_275_the_filer_gives(
    take_home_service: TakeHomeService, partner: str, expected: str
) -> None:
    kinds = artifact_kinds()
    given = (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(expected)),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )
    sheet = schedule_b_sheet(
        take_home_service, "70000", (IDENTIFIER, "ca-qc/schedule_b_line_14"), PARTS, *given
    )

    assert sheet.get(SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12).value == D(expected)


def test_line_12_is_zero_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    sheet = schedule_b_sheet(
        take_home_service, "70000", (IDENTIFIER, "ca-qc/schedule_b_line_14"), PARTS
    )

    assert sheet.get(SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12).value == D("0")


def test_line_12_is_zero_when_the_partner_net_income_is_given_for_no_spouse(
    take_home_service: TakeHomeService,
) -> None:
    kinds = artifact_kinds()
    given = (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("20000")),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D("20000")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 0),
    )
    sheet = schedule_b_sheet(
        take_home_service, "70000", (IDENTIFIER, "ca-qc/schedule_b_line_14"), PARTS, *given
    )

    assert sheet.get(SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12).value == D("0")


def test_the_part_reads_a_blank_spouse_line_275_as_zero() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    step = part["capabilities"][0]
    assert step == {
        "name": "core/sum",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {"parts": ["ca-qc/spouse_line_275"]},
        "blank": {"ca-qc/spouse_line_275": "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_line_14_reads_a_negative_partner_net_income_as_zero(
    take_home_service: TakeHomeService,
) -> None:
    kinds = artifact_kinds()
    given = (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("-500")),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D("-500")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )
    floored = "ca-qc/schedule_b_spouse_net_income_line_12_not_below_zero"
    sheet = schedule_b_sheet(
        take_home_service, "70000", (IDENTIFIER, floored, "ca-qc/schedule_b_line_14"), PARTS, *given
    )

    assert sheet.get(SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12).value == D("-500")
    assert sheet.get(artifact_kinds().kind(floored)).value == D("0")


def test_the_floor_is_a_step_of_the_part_that_passes_a_blank_on() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["capabilities"][1] == {
        "name": "core/sum_not_below_zero",
        "title": "Amount from line 275 of your spouse's return",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {"parts": [IDENTIFIER]},
        "blank": {IDENTIFIER: "pass_on"},
        "produces": {"output": IDENTIFIER + "_not_below_zero"},
    }
