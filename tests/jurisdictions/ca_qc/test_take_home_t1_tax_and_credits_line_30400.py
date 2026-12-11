"""5005-R (2025) line 81 and line 30400, "Amount for an eligible dependant (complete Schedule 5)":
one core/record_total over Schedule 5's amount allowed, 0.00 for a salary-only filer."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import ELIGIBLE_DEPENDANT_AMOUNT_LINE_81
from tests.jurisdictions.ca_qc.basic_personal_amount_support import sheets
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PART = "t1_tax_and_credits_line_30400.yaml"
IDENTIFIER = "ca-qc/eligible_dependant_amount_line_81"


def test_the_line_is_zero_without_a_dependant_at_each_salary(
    take_home_service: TakeHomeService,
) -> None:
    _, sheet = sheets(take_home_service, "70000")

    assert sheet.get(ELIGIBLE_DEPENDANT_AMOUNT_LINE_81).value == D("0.00")


def test_the_part_is_one_record_total_over_schedule_5_amount_allowed() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/t1_tax_and_credits"}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/record_total",
        "title": "Amount for an eligible dependant",
        "reference": "30400",
        "unit": "ca/cad",
        "consumes": {"records": "ca/schedule_5.eligible_dependant_amount_allowed"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is ELIGIBLE_DEPENDANT_AMOUNT_LINE_81
    assert isinstance(ELIGIBLE_DEPENDANT_AMOUNT_LINE_81, AmountKind)
    assert non_negative(ELIGIBLE_DEPENDANT_AMOUNT_LINE_81)
