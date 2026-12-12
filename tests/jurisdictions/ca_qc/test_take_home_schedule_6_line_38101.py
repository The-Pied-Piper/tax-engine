"""Quebec Schedule 6 (5005-S6, 2025) line 38101, as the real parts wire it.

Form text (CRA 5005-S6 (2025), Step 1): "Line 38101: Do you have an eligible spouse? 1 Yes or 2
No". The optional answer is a count, 1 for yes and 0 for no, checked by `ca/yes_or_no_count`, which
refuses a count above 1; a request that gives none is read as 1, so that the eligible spouse follows
the T1 answer (see `test_take_home_schedule_6_eligible_spouse.py` for the narrowed count).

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

INPUT_PART = "schedule_6_line_38101_inputs.yaml"
LINE_PART = "schedule_6_line_38101.yaml"
FORM = "ca-qc/schedule_6"
ANSWER = "ca-qc/cwb_eligible_spouse_line_38101"
CHECKED = "ca-qc/cwb_eligible_spouse_checked_line_38101"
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


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _checked(take_home_service: TakeHomeService, answer: int | None = None) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    worksheets = take_home_service(HEADER, FORM_PART, INPUT_PART, LINE_PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value = sheet.get(quebec_kinds().kind(CHECKED)).value
    assert isinstance(value, int)
    return value


def test_the_input_part_declares_the_optional_answer_with_no_default() -> None:
    part = _part(INPUT_PART)

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert {key: declaration[key] for key in ("name", "reference", "required", "default")} == {
        "name": ANSWER,
        "reference": "38101",
        "required": False,
        "default": None,
    }


def test_the_line_part_is_one_yes_or_no_check_that_reads_a_blank_as_1() -> None:
    part = _part(LINE_PART)

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step["name"] == "ca/yes_or_no_count"
    assert step["consumes"] == {"count": ANSWER}
    assert step["blank"] == {"count": "1"}
    assert step["produces"] == {"output": CHECKED}


@pytest.mark.parametrize("identifier", [ANSWER, CHECKED])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)


@pytest.mark.parametrize(("answer", "expected"), [(None, 1), (0, 0), (1, 1)])
def test_a_blank_answer_is_read_as_1(
    take_home_service: TakeHomeService, answer: int | None, expected: int
) -> None:
    assert _checked(take_home_service, answer) == expected


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, 2)
