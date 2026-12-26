"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part A line 12, "Amount from line 275 of your spouse's
return (spouse on December 31, 2025)". It is the spouse's line 275 (`ca-qc/spouse_line_275`, worked
out from Schedule 5 line 4 and the spouse's working income when the filer gives none, see
`test_take_home_schedule_b_spouse_line_275.py`), counted only for a filer who had a spouse on
December 31. A request that gives no figure reads as 0."""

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
def test_line_12_is_the_spouse_line_275_worked_out_from_the_partner_net_income(
    take_home_service: TakeHomeService, partner: str, expected: str
) -> None:
    kinds = artifact_kinds()
    given = (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)),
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
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 0),
    )
    sheet = schedule_b_sheet(
        take_home_service, "70000", (IDENTIFIER, "ca-qc/schedule_b_line_14"), PARTS, *given
    )

    assert sheet.get(SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12).value == D("0")


def test_the_part_counts_the_spouse_line_275_only_with_a_spouse() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    (step,) = part["capabilities"]
    assert step == {
        "name": "core/times_count",
        "title": "Amount from line 275 of your spouse's return",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "amount": "ca-qc/spouse_line_275",
            "count": "ca-qc/schedule_b_spouse_on_december_31",
        },
        "produces": {"output": IDENTIFIER},
    }
