"""Quebec Schedule P (TP-1.D.P-V, 2025) Part B, line 50, the designated dependent child, as the
real parts wire it.

Form text (Revenu Quebec TP-1.D-V (2025-12), Schedule P, Part B): "B Information about a designated
dependent child. If applicable, enter the last name and first name of the designated dependent
child (see the definition at line 456 in the guide)." The input is the number of designated
children, 0 or 1: the form asks whether a child was designated, and the child's name and social
insurance number are not taken. It is not the Schedule K dependent child count (a different
definition) and not the eligible dependant of 5005-S6 line 38100. `ca/yes_or_no_count` checks it
and refuses a count above 1; a request that gives none is read as 0.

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

INPUT_PART = "schedule_p_line_50_inputs.yaml"
LINE_PART = "schedule_p_line_50.yaml"
FORM = "ca-qc/schedule_p"
ANSWER = "ca-qc/schedule_p_designated_child_line_50"
CHECKED = "ca-qc/schedule_p_designated_child_checked_line_50"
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


def _line_50(take_home_service: TakeHomeService, answer: int | None = None) -> int:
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


def test_the_input_part_declares_the_optional_answer_with_the_default_0() -> None:
    part = _part(INPUT_PART)

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert {key: declaration[key] for key in ("name", "reference", "required", "default")} == {
        "name": ANSWER,
        "reference": "50",
        "required": False,
        "default": "0",
    }
    assert declaration["basis"] == (
        "Information about a designated dependent child. If applicable, enter the last name and "
        "first name of the designated dependent child (see the definition at line 456 in the guide)"
    )


def test_the_line_part_is_one_yes_or_no_check() -> None:
    part = _part(LINE_PART)

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step["name"] == "ca/yes_or_no_count"
    assert step["consumes"] == {"count": ANSWER}
    assert step["produces"] == {"output": CHECKED}


@pytest.mark.parametrize("identifier", [ANSWER, CHECKED])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)


def test_a_request_that_gives_no_answer_is_read_as_0(take_home_service: TakeHomeService) -> None:
    assert _line_50(take_home_service) == 0


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _line_50(take_home_service, 2)
