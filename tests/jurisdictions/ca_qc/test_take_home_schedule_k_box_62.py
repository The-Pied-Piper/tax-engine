"""Schedule K (2025) box 62, the months checked in the year, as the real parts wire it.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "Add boxes 60 and
61. = 62". `core/sum` adds the two boxes, each the count of the months checked in its half, so
box 62 is the number of months checked in the year. The months are hand-counted, not printed, and
do not depend on the salary. The real form declaration is checked on its own: it exports box 62.

The real month input part, the twelve month check parts and the parts of boxes 60, 61 and 62 are
composed under a test-local header and form declaration over the Quebec package list of
`support.py`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_MONTHS_TOTAL_BOX_62
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import BOX_PARTS, FORM, box_value
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import MONTHS
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
LINE_PART = QUEBEC_PARTS / "tp1_schedule_k_box_62.yaml"
FORM_DECLARATION = QUEBEC_PARTS / "tp1_schedule_k.yaml"
BOX_62 = "ca-qc/schedule_k_months_total_box_62"


def _box_62(take_home_service: TakeHomeService, checked: dict[str, int]) -> Decimal:
    return box_value(take_home_service, MONTHS, BOX_PARTS, BOX_62, checked)


@pytest.mark.parametrize(
    ("checked", "months"),
    [
        ({}, "0.00"),
        ({"march": 1, "july": 1, "december": 1}, "3.00"),
        (dict.fromkeys(MONTHS, 1), "12.00"),
    ],
    ids=["no month", "months of both halves", "all twelve"],
)
def test_box_62_is_the_number_of_months_checked(
    take_home_service: TakeHomeService, checked: dict[str, int], months: str
) -> None:
    assert _box_62(take_home_service, checked) == D(months)


def test_a_month_answer_of_2_is_refused_before_box_62(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _box_62(take_home_service, {"august": 2})


def test_the_part_is_one_sum_of_boxes_60_and_61() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/sum",
        "reference": "62",
        "unit": "core/months",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-qc/schedule_k_months_january_to_june_box_60",
                "ca-qc/schedule_k_months_july_to_december_box_61",
            ]
        },
        "produces": {"output": BOX_62},
    }


def test_the_form_declaration_exports_box_62() -> None:
    declaration = yaml.safe_load(FORM_DECLARATION.read_text(encoding="utf-8"))

    assert declaration["form"]["name"] == FORM
    assert declaration["form"]["required"] is True
    assert BOX_62 in declaration["form"]["exports"]


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(BOX_62)

    assert kind is SCHEDULE_K_MONTHS_TOTAL_BOX_62
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
