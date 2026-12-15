"""Schedule K (2025) box 75, the spouse's months from July to December, as the real parts wire it.

Part B, section 2 (the spouse's months, boxes 74 to 76; its printed wording is to be confirmed):
box 75 counts the months checked for line 64, which means the spouse was covered all year (the
optional-answer ruling of line 50, 19 Nov 2026), so a yes is 6 months of the half and a no is 0.
The `ca-qc/schedule_k_months_box_75` dataset holds those two rows (a copy of box 61's) and
`ca/amount_by_count` reads the checked answer to line 64. The months are hand-computed, not
printed.

The real input part, the line 64 part and the box 75 part are composed under a test-local header
and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PARTS = (
    "tp1_schedule_k_line_64_input.yaml",
    "tp1_schedule_k_line_64.yaml",
    "tp1_schedule_k_box_75.yaml",
)
LINE_PART = QUEBEC_PARTS / "tp1_schedule_k_box_75.yaml"
FORM = "ca-qc/tp1_schedule_k"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
BOX = "ca-qc/schedule_k_spouse_months_july_to_december_box_75"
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
        - {BOX}
    capabilities: []
    """)


def _box_75(take_home_service: TakeHomeService, answer: int | None = None) -> Decimal:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_64), answer))
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value: Decimal = sheet.get(quebec_kinds().kind(BOX)).value
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, "0.00"), (1, "6.00")])
def test_box_75_is_0_by_default_and_6_when_line_64_is_yes(
    take_home_service: TakeHomeService, answer: int | None, expected: str
) -> None:
    assert _box_75(take_home_service, answer) == D(expected)


def test_the_part_is_one_amount_by_count_step_on_the_checked_answer() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "ca/amount_by_count",
        "title": "Number of months checked from July to December, spouse",
        "reference": "75",
        "unit": "core/months",
        "params": {"table": "ca-qc/schedule_k_months_box_75"},
        "consumes": {"count": "ca-qc/schedule_k_spouse_group_plan_covered_checked_line_64"},
        "produces": {"output": BOX},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(BOX)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
