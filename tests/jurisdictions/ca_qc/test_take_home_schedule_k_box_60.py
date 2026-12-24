"""Schedule K (2025) box 60, the months checked from January to June, as the real parts wire it.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "Number of months
checked from January to June ... 60", beside the Month(s) column January to June. The box adds the
six month figures (each the checked count as months, 1 or 0), so the months checked are
counted; months from July to December and line 50 do not count. The figures are hand-counted,
not printed, and do not depend on the salary.

The real month input part, the six check and months parts and the box 60 part are composed
under a test-local header and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import (
    BOX_PARTS,
    MONTHS,
    box_value,
    month_id,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
HALF = ("january", "february", "march", "april", "may", "june")
PART = "tp1_schedule_k_box_60.yaml"
BOX_60 = "ca-qc/schedule_k_months_january_to_june_box_60"


def _box_60(take_home_service: TakeHomeService, checked: dict[str, int]) -> Decimal:
    return box_value(take_home_service, MONTHS, BOX_PARTS, BOX_60, checked)


def test_box_60_is_6_when_every_month_of_the_half_is_checked(
    take_home_service: TakeHomeService,
) -> None:
    assert _box_60(take_home_service, dict.fromkeys(HALF, 1)) == D("6.00")


def test_box_60_counts_the_months_checked_and_leaves_out_the_other_half(
    take_home_service: TakeHomeService,
) -> None:
    checked = {"january": 1, "march": 1, "june": 1, "july": 1, "december": 1}

    assert _box_60(take_home_service, checked) == D("3.00")


def test_box_60_is_0_when_no_month_is_checked(take_home_service: TakeHomeService) -> None:
    assert _box_60(take_home_service, {}) == D("0.00")


def test_a_month_answer_of_2_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _box_60(take_home_service, {"march": 2})


def test_the_part_is_one_sum_of_the_six_month_checks() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/sum",
        "title": "Number of months checked from January to June",
        "reference": "60",
        "unit": "core/months",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {"parts": [f"{month_id(month)}_months" for month in HALF]},
        "produces": {"output": BOX_60},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(BOX_60)

    assert kind is SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
