"""5005-R (2025) line 78 and line 30000, "Basic personal amount": one core/record_total over the
export of the form that works the amount out (`ca-qc/t1_basic_personal_amount`), which line 85
adds."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import BASIC_PERSONAL_AMOUNT_LINE_78
from tests.jurisdictions.ca_qc.basic_personal_amount_support import sheets
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PART = "t1_tax_and_credits_line_78.yaml"
IDENTIFIER = "ca-qc/basic_personal_amount_line_78"


def test_the_line_is_the_basic_personal_amount_at_each_salary(
    take_home_service: TakeHomeService,
) -> None:
    _, sheet = sheets(take_home_service, "70000")

    assert sheet.get(BASIC_PERSONAL_AMOUNT_LINE_78).value == D("16129.00")


def test_the_part_is_one_record_total_over_the_split_form_export() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/t1_tax_and_credits"}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/record_total",
        "title": "Basic personal amount",
        "reference": "30000",
        "unit": "ca/cad",
        "consumes": {"records": "ca-qc/t1_basic_personal_amount.basic_personal_amount"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is BASIC_PERSONAL_AMOUNT_LINE_78
    assert isinstance(BASIC_PERSONAL_AMOUNT_LINE_78, AmountKind)
    assert non_negative(BASIC_PERSONAL_AMOUNT_LINE_78)
