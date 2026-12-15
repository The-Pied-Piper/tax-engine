"""Schedule K (2025) box 76, the spouse's months checked in the year, as the real parts wire it.

Part B, section 2 (the spouse's months, boxes 74 to 76; its printed wording is to be confirmed):
box 76 adds boxes 74 and 75 as box 62 adds boxes 60 and 61. `core/sum` adds the two boxes, which are
6 months each when the answer to line 64 is yes and 0 each when it is no, so box 76 is 12 or 0. The
months are hand-computed, not printed.

The real input part and the parts of line 64 and boxes 74, 75 and 76 are composed under a test-local
header and form declaration over the Quebec package list of `support.py`.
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
    "tp1_schedule_k_box_74.yaml",
    "tp1_schedule_k_box_75.yaml",
    "tp1_schedule_k_box_76.yaml",
)
LINE_PART = QUEBEC_PARTS / "tp1_schedule_k_box_76.yaml"
FORM = "ca-qc/tp1_schedule_k"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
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


def _box_76(take_home_service: TakeHomeService, answer: int | None = None) -> Decimal:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_64), answer))
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value: Decimal = sheet.get(quebec_kinds().kind(BOX_76)).value
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, "0.00"), (1, "12.00")])
def test_box_76_is_0_by_default_and_12_when_line_64_is_yes(
    take_home_service: TakeHomeService, answer: int | None, expected: str
) -> None:
    assert _box_76(take_home_service, answer) == D(expected)


def test_the_part_is_one_sum_of_boxes_74_and_75() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/sum",
        "reference": "76",
        "unit": "core/months",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-qc/schedule_k_spouse_months_january_to_june_box_74",
                "ca-qc/schedule_k_spouse_months_july_to_december_box_75",
            ]
        },
        "produces": {"output": BOX_76},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(BOX_76)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
