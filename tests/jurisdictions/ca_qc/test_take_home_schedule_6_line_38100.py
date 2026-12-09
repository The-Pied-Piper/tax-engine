"""Quebec Schedule 6 (5005-S6, 2025) line 38100, the eligible dependant answer, as the real parts
wire it.

Form text (CRA 5005-S6 (2025), Step 2): "Line 38100: Do you have an eligible dependant? 1 Yes or
2 No". The input is the number of eligible dependants, 0 or 1, taken as the form takes it: it is
not the Schedule P designated child (line 50) and not the Schedule K dependent child count, whose
sets of children differ. `ca/yes_or_no_count` checks it and refuses a count above 1; a request that
gives none is read as 0. Lines 19, 21 and 24 choose by the checked answer (see
`end_to_end/test_schedule_6.py` for the figures).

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

INPUT_PART = "schedule_6_line_38100_inputs.yaml"
LINE_PART = "schedule_6_line_38100.yaml"
FORM = "ca-qc/schedule_6"
ANSWER = "ca-qc/cwb_eligible_dependant_line_38100"
CHECKED = "ca-qc/cwb_eligible_dependant_checked_line_38100"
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


def test_the_input_part_declares_the_optional_answer_with_the_default_0() -> None:
    part = _part(INPUT_PART)

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert {key: declaration[key] for key in ("name", "reference", "required", "default")} == {
        "name": ANSWER,
        "reference": "38100",
        "required": False,
        "default": "0",
    }
    assert declaration["basis"] == ("Line 38100: Do you have an eligible dependant? 1 Yes or 2 No")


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
    assert _checked(take_home_service) == 0


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, 2)
