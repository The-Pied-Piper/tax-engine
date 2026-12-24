"""Schedule K (2025) box 76, the spouse's months checked in the year, as the real parts wire it.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 2): "check YES for each
applicable situation and check the month(s) for which the situation(s) applied to your spouse (for
at least one day)" and "Add boxes 74 and 75. = 76". The months before the check are the greater of
boxes 74 and 75 added (`core/sum`) and the 12 months a checked line 73 enters when no month is
checked (guide TP-1.G-V (2025-12), "Other situations (lines 59 and 73 of Schedule K)": "Enter '12'
on line 62 or 76 of Schedule K, as applicable"; "Your spouse died in 2025": "Check box 73 in
section 2 of Part B of Schedule K and the month(s) following the month of death"); box 76 is
those months once the spouse's situations and months are found to agree. The months are
hand-counted, not printed.

The real parts of lines 64 to 73, the twelve spouse month checks and boxes 74 to 76 are composed
under a test-local header and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError, InputBelowBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import PART_B2, PART_D
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PARTS = (PART_D[0], *PART_B2)
FORM = "ca-qc/tp1_schedule_k"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
LINE_68 = "ca-qc/schedule_k_spouse_full_time_student_line_68"
LINE_73 = "ca-qc/schedule_k_spouse_other_situations_line_73"
BOX_76 = "ca-qc/schedule_k_spouse_months_total_box_76"
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {BOX_76}
    capabilities: []
    """)


def _box_76(take_home_service: TakeHomeService, answers: dict[str, int]) -> Decimal:
    """Box 76 for the answers by identifier (a spouse month is given as `month:<name>`)."""
    kinds = quebec_kinds()
    given: list[Artifact[Any]] = [
        Artifact(
            kinds.kind(f"ca-qc/schedule_k_spouse_month_{key[6:]}" if key[:6] == "month:" else key),
            n,
        )
        for key, n in answers.items()
    ]
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value: Decimal = sheet.get(kinds.kind(BOX_76)).value
    return value


@pytest.mark.parametrize(
    ("answers", "months"),
    [
        ({}, "0.00"),
        ({LINE_64: 1, "month:march": 1, "month:july": 1, "month:december": 1}, "3.00"),
        ({LINE_64: 1, **{f"month:{m}": 1 for m in MONTHS}}, "12.00"),
        ({LINE_73: 1}, "12.00"),
        ({LINE_73: 1, "month:october": 1, "month:november": 1, "month:december": 1}, "3.00"),
        ({LINE_64: 1, LINE_68: 1, "month:may": 1}, "1.00"),
        ({LINE_73: 0}, "0.00"),
    ],
    ids=[
        "nothing answered", "months of both halves", "all twelve", "line 73 yes alone",
        "line 73 yes with the months after a death", "two situations sharing one month",
        "line 73 no",
    ],
)  # fmt: skip
def test_box_76_is_the_greater_of_the_months_checked_and_the_12_of_line_73(
    take_home_service: TakeHomeService, answers: dict[str, int], months: str
) -> None:
    assert _box_76(take_home_service, answers) == D(months)


@pytest.mark.parametrize(
    "answers",
    [{LINE_64: 1}, {"month:may": 1}],
    ids=["a situation with no month", "a month with no situation"],
)
def test_a_situation_without_a_month_or_a_month_without_a_situation_is_refused(
    take_home_service: TakeHomeService, answers: dict[str, int]
) -> None:
    with pytest.raises(InputBelowBoundError):
        _box_76(take_home_service, answers)


def test_a_month_answer_of_2_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _box_76(take_home_service, {LINE_64: 1, "month:august": 2})


def test_the_part_is_the_greater_of_the_months_counted_by_the_check() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / "tp1_schedule_k_box_76.yaml").read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/times_count",
        "reference": "76",
        "unit": "core/months",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "amount": "ca-qc/schedule_k_spouse_months_before_check_box_76",
            "count": "ca-qc/schedule_k_spouse_months_and_situations_agree_checked",
        },
        "produces": {"output": BOX_76},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(BOX_76)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
