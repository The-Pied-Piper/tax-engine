"""Schedule K (2025) box 62, the months checked in the year, as the real parts wire it.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "Add boxes 60 and
61. = 62". The months before the check are the greater of boxes 60 and 61 added (`core/sum`, each
box the count of the months checked in its half) and the 12 months a checked line 59 enters; box 62
is those months once the situations and months are found to agree (see
`test_schedule_k_months_and_situations_check.py`). Guide TP-1.G-V (2025-12),
"Other situations (lines 59 and 73 of Schedule K)": "Enter '12' on line 62 or 76 of Schedule K, as
applicable" (the 12 is the printed 12 of line 85). The months are hand-counted, not printed, and do
not depend on the salary. The real form declaration is checked on its own: it exports box 62
and not the ten answers of lines 50 to 59.

The real month input part, line 59 and the parts of boxes 60, 61 and 62 are composed under a
test-local header and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_MONTHS_TOTAL_BOX_62
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import BOX_PARTS, MONTHS, box_value
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
LINE_PART = QUEBEC_PARTS / "tp1_schedule_k_box_62.yaml"
FORM_DECLARATION = QUEBEC_PARTS / "tp1_schedule_k.yaml"
BOX_62 = "ca-qc/schedule_k_months_total_box_62"
MONTHS_BEFORE_CHECK = "ca-qc/schedule_k_months_before_check_box_62"


def _box_62(
    take_home_service: TakeHomeService, checked: dict[str, int], line_59: int | None = None
) -> Decimal:
    return box_value(take_home_service, MONTHS, BOX_PARTS, BOX_62, checked, line_59)


@pytest.mark.parametrize(
    ("checked", "line_59", "months"),
    [
        ({}, None, "0.00"),
        ({"march": 1, "july": 1, "december": 1}, None, "3.00"),
        (dict.fromkeys(MONTHS, 1), None, "12.00"),
        ({}, 1, "12.00"),
        ({"march": 1, "july": 1, "december": 1}, 1, "12.00"),
        ({"march": 1, "july": 1, "december": 1}, 0, "3.00"),
    ],
    ids=[
        "no month", "months of both halves", "all twelve",
        "line 59 yes alone", "line 59 yes with 3 months", "line 59 no with 3 months",
    ],
)  # fmt: skip
def test_box_62_is_the_greater_of_the_months_checked_and_the_12_of_line_59(
    take_home_service: TakeHomeService, checked: dict[str, int], line_59: int | None, months: str
) -> None:
    assert _box_62(take_home_service, checked, line_59) == D(months)


def test_a_month_answer_of_2_is_refused_before_box_62(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _box_62(take_home_service, {"august": 2})


def test_the_parts_are_the_sum_the_line_59_months_the_greater_the_check_and_the_box() -> None:
    names = (
        "tp1_schedule_k_box_62_months_checked.yaml",
        "tp1_schedule_k_line_59_months.yaml",
        "tp1_schedule_k_box_62_months_entered.yaml",
        "tp1_schedule_k_box_62.yaml",
    )
    steps = {
        name: yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8")) for name in names
    }

    for part in steps.values():
        assert list(part) == ["form", "capabilities"]
        assert part["form"] == {"name": FORM_NAME}
    assert [part["capabilities"] for part in steps.values()] == [
        [
            {
                "name": "core/sum",
                "title": "Months checked in boxes 60 and 61",
                "unit": "core/months",
                "params": {"rounding": "ca-qc/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-qc/schedule_k_months_january_to_june_box_60",
                        "ca-qc/schedule_k_months_july_to_december_box_61",
                    ]
                },
                "produces": {"output": "ca-qc/schedule_k_months_checked_boxes_60_61"},
            }
        ],
        [
            {
                "name": "core/times_count",
                "title": "Months entered for the other situations",
                "unit": "core/months",
                "params": {"rounding": "ca-qc/cent_rounding"},
                "consumes": {
                    "amount": "ca-qc/schedule_k_months_in_year_line_85",
                    "count": "ca-qc/schedule_k_other_situations_checked_line_59",
                },
                "produces": {"output": "ca-qc/schedule_k_other_situations_months_line_59"},
            }
        ],
        [
            {
                "name": "core/greater_of",
                "title": "Months checked or entered",
                "unit": "core/months",
                "consumes": {
                    "amounts": [
                        "ca-qc/schedule_k_months_checked_boxes_60_61",
                        "ca-qc/schedule_k_other_situations_months_line_59",
                    ]
                },
                "produces": {"output": MONTHS_BEFORE_CHECK},
            }
        ],
        [
            {
                "name": "core/times_count",
                "reference": "62",
                "unit": "core/months",
                "params": {"rounding": "ca-qc/cent_rounding"},
                "consumes": {
                    "amount": MONTHS_BEFORE_CHECK,
                    "count": "ca-qc/schedule_k_months_and_situations_agree_checked",
                },
                "produces": {"output": BOX_62},
            }
        ],
    ]


def test_the_form_declaration_exports_box_62_and_not_the_ten_answers() -> None:
    declaration = yaml.safe_load(FORM_DECLARATION.read_text(encoding="utf-8"))
    exports = declaration["form"]["exports"]

    assert declaration["form"]["name"] == FORM_NAME
    assert declaration["form"]["required"] is True
    assert BOX_62 in exports
    # The ten checked answers are read inside the form by the months check, not exported.
    assert [name for name in exports if "_checked_line_" in name] == []


@pytest.mark.parametrize(
    "identifier",
    [
        BOX_62,
        MONTHS_BEFORE_CHECK,
        "ca-qc/schedule_k_months_checked_boxes_60_61",
        "ca-qc/schedule_k_other_situations_months_line_59",
    ],
)
def test_the_kinds_are_registered_non_negative_decimal_amounts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    if identifier == BOX_62:
        assert kind is SCHEDULE_K_MONTHS_TOTAL_BOX_62
