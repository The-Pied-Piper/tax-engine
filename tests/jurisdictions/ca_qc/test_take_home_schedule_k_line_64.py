"""Schedule K (2025) line 64, the spouse's group plan answer, as the real parts wire it.

Part B, section 2 is the spouse's own months, for a filer who chooses to pay the spouse's premium
(Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C: "If you wish to pay your spouse's premium,
complete lines 91 through 97", with the spouse's months in boxes 74 to 76). Line 64 is section 1's
line 50 for the spouse; its printed wording is to be confirmed, so the declaration test pins the
name, the reference "64", the optional default 0 and that a title and a basis are given, not their
words. The answer is an optional count, 1 for yes and 0 for no, read as 0 when left out;
`ca/yes_or_no_count` checks it and refuses a count above 1, as line 50 does.

The real input part and line part are composed under a test-local header and form declaration over
the Quebec package list of `support.py`.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

INPUT_PART = QUEBEC_PARTS / "tp1_schedule_k_line_64_input.yaml"
LINE_PART = QUEBEC_PARTS / "tp1_schedule_k_line_64.yaml"
FORM = "ca-qc/tp1_schedule_k"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
CHECKED = "ca-qc/schedule_k_spouse_group_plan_covered_checked_line_64"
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
        - {CHECKED}
    capabilities: []
    """)


def _line_64(take_home_service: TakeHomeService, answer: int | None = None) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_64), answer))
    worksheets = take_home_service(
        HEADER, FORM_PART, *(part.name for part in (INPUT_PART, LINE_PART))
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets[FORM]
    value: int = sheet.get(quebec_kinds().kind(CHECKED)).value
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_line_64_is_0_when_left_out_or_no_and_1_when_yes(
    take_home_service: TakeHomeService, answer: int | None, expected: int
) -> None:
    assert _line_64(take_home_service, answer) == expected


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _line_64(take_home_service, 2)


def test_the_input_part_declares_the_optional_answer_with_the_default_0() -> None:
    part = yaml.safe_load(INPUT_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert declaration.keys() == {"name", "title", "reference", "required", "default", "basis"}
    assert declaration["name"] == LINE_64
    assert declaration["reference"] == "64"
    assert declaration["required"] is False
    assert declaration["default"] == "0"
    assert declaration["title"]
    assert declaration["basis"]


def test_the_line_part_is_one_yes_or_no_check() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "ca/yes_or_no_count",
        "title": "Spouse covered by a group drug plan, checked",
        "consumes": {"count": LINE_64},
        "blank": {"count": "pass_on"},
        "produces": {"output": CHECKED},
    }


@pytest.mark.parametrize("identifier", [LINE_64, CHECKED])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)
