"""Schedule K (2025) Part B, section 1: the situations (lines 50 to 59) and the months agree.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "check YES for each
applicable situation and check the month(s) for which the situation(s) applied to you (for at least
one day)". A situation needs a month and a month needs a situation, so the ten Yes answers of lines
50 to 59 and the months before the check (the greater of boxes 60 and 61 added and the 12 months a
checked line 59 enters) must agree: no month and no yes, or a month and at least one yes. A caller
who answers inconsistently is refused with `InputBelowBoundError` from the check step, before box
62. Line 59 enters 12 months by itself, so it needs no month checked. The conditions dataset and
its figures are pinned in `test_schedule_k_months_and_situations_datasets.py`.

The real input, check, months and box parts are composed under a test-local header and form
declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import (
    BOX_PARTS,
    MONTHS,
    box_value_given,
    month_id,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
BOX_62 = "ca-qc/schedule_k_months_total_box_62"
MONTHS_BEFORE_CHECK = "ca-qc/schedule_k_months_before_check_box_62"
AGREE = "ca-qc/schedule_k_months_and_situations_agree"
AGREE_CHECKED = "ca-qc/schedule_k_months_and_situations_agree_checked"
PRINTED = (
    "check YES for each applicable situation and check the month(s) for which the situation(s) "
    "applied to you (for at least one day)"
)
# (line, slug) of the ten situations, in line order.
SITUATIONS = (
    ("50", "group_plan_covered"),
    ("51", "mess_claim_slip"),
    ("52", "last_resort_assistance"),
    ("53", "under_18_not_married"),
    ("54", "full_time_student"),
    ("55", "registered_indian_or_inuk"),
    ("56", "james_bay_beneficiary"),
    ("57", "chsld_resident"),
    ("58", "functional_impairment"),
    ("59", "other_situations"),
)
CHECKED = [f"ca-qc/schedule_k_{slug}_checked_line_{line}" for line, slug in SITUATIONS]


def _box_62(take_home_service: TakeHomeService, yes: tuple[str, ...], months: int) -> Decimal:
    """Box 62 for the situations answered yes (by line) and the first `months` months checked."""
    kinds = quebec_kinds()
    slugs = dict(SITUATIONS)
    given: list[Artifact[int]] = [
        Artifact(kinds.kind(f"ca-qc/schedule_k_{slugs[line]}_line_{line}"), 1) for line in yes
    ]
    given += [Artifact(kinds.kind(month_id(month)), 1) for month in MONTHS[:months]]
    return box_value_given(take_home_service, MONTHS, BOX_PARTS, BOX_62, tuple(given))


@pytest.mark.parametrize(
    ("yes", "months", "box_62"),
    [
        ((), 0, "0.00"),
        (("50",), 1, "1.00"),
        *(((str(line),), 1, "1.00") for line in range(51, 59)),
        (("59",), 0, "12.00"),
        (("59",), 3, "12.00"),
    ],
    ids=[
        "nothing answered", "line 50 and one month",
        *(f"line {line} and one month" for line in range(51, 59)),
        "line 59 alone", "line 59 with months",
    ],
)  # fmt: skip
def test_answers_that_agree_are_accepted(
    take_home_service: TakeHomeService, yes: tuple[str, ...], months: int, box_62: str
) -> None:
    assert _box_62(take_home_service, yes, months) == D(box_62)


@pytest.mark.parametrize(
    ("yes", "months"),
    [((), 1), (("50",), 0), (("54",), 0)],
    ids=["months with no yes", "line 50 yes with no months", "line 54 yes with no months"],
)
def test_answers_that_disagree_are_refused(
    take_home_service: TakeHomeService, yes: tuple[str, ...], months: int
) -> None:
    with pytest.raises(InputBelowBoundError):
        _box_62(take_home_service, yes, months)


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    return part


def test_the_agree_part_counts_the_conditions_over_the_ten_answers_and_the_months() -> None:
    part = _part("tp1_schedule_k_months_and_situations_agree.yaml")

    assert part["capabilities"] == [
        {
            "name": "ca/count_by_conditions",
            "title": "Situations and months checked agree",
            "params": {"conditions": "ca-qc/schedule_k_months_and_situations_conditions"},
            "consumes": {"counts": CHECKED, "amounts": [MONTHS_BEFORE_CHECK]},
            "produces": {"output": AGREE},
        }
    ]


def test_the_check_part_refuses_a_count_below_the_minimum_of_1() -> None:
    part = _part("tp1_schedule_k_months_and_situations_check.yaml")

    assert part["capabilities"] == [
        {
            "name": "core/count_at_least_figure",
            "title": "Situations and months checked agree, checked",
            "params": {"minimum": "ca-qc/schedule_k_months_and_situations_minimum"},
            "consumes": {"count": AGREE},
            "produces": {"output": AGREE_CHECKED},
        }
    ]


@pytest.mark.parametrize("identifier", [AGREE, AGREE_CHECKED])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)
