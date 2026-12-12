"""5005-R (2025) line 80 and line 30300, "Spouse or common-law partner amount (complete Schedule
5)": one core/record_total over Schedule 5's amount claimed, 0.00 for a salary-only filer."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SPOUSE_AMOUNT_LINE_80
from tests.jurisdictions.ca_qc.basic_personal_amount_support import sheets
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PART = "t1_tax_and_credits_line_30300.yaml"
IDENTIFIER = "ca-qc/spouse_amount_line_80"


def test_the_line_is_zero_without_a_partner_at_each_salary(
    take_home_service: TakeHomeService,
) -> None:
    _, sheet = sheets(take_home_service, "70000")

    assert sheet.get(SPOUSE_AMOUNT_LINE_80).value == D("0.00")


def test_the_part_is_one_record_total_over_schedule_5_amount_claimed() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/t1_tax_and_credits"}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/record_total",
        "title": "Spouse or common-law partner amount",
        "reference": "30300",
        "unit": "ca/cad",
        "consumes": {"records": "ca/schedule_5.spouse_amount_claimed"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SPOUSE_AMOUNT_LINE_80
    assert isinstance(SPOUSE_AMOUNT_LINE_80, AmountKind)
    assert non_negative(SPOUSE_AMOUNT_LINE_80)
