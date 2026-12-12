"""Quebec Schedule 6 (5005-S6, 2025) eligible spouse, as the real parts wire it.

Form text (CRA 5005-S6 (2025), Step 1): "Line 38101: Do you have an eligible spouse? 1 Yes or 2
No". An eligible spouse is narrower than a spouse or common-law partner, so the line has its own
optional answer (1 or 0, checked, a blank read as the Quebec T1 form's spouse or common-law
partner answer on December 31, 1 or 0, a blank there read as 0). The count is 1 only with both.
Lines 17, 19, 21 and 24 choose by it (see `end_to_end/test_schedule_6.py` for the figures).

The real T1 birth year parts and the eligible spouse part are composed under a test-local header
and form declaration over the Quebec package list of `support.py`.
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
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds
from tests.kinds import non_negative

FORM = "ca-qc/schedule_6"
ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_ANSWER = "ca-qc/cwb_eligible_spouse_line_38101"
ELIGIBLE_SPOUSE = "ca-qc/cwb_eligible_spouse"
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
        - {ELIGIBLE_SPOUSE}
    capabilities: []
    """)


def _eligible_spouse(
    take_home_service: TakeHomeService, answer: int | None = None, line_answer: int | None = None
) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    if line_answer is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_ANSWER), line_answer))
    worksheets = take_home_service(
        HEADER,
        FORM_PART,
        "schedule_6_line_38101_inputs.yaml",
        "schedule_6_line_38101.yaml",
        "schedule_6_eligible_spouse.yaml",
        *T1_BIRTH_YEAR_PARTS,
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets[FORM]
    value = sheet.get(quebec_kinds().kind(ELIGIBLE_SPOUSE)).value
    assert isinstance(value, int)
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_the_eligible_spouse_is_the_t1_answer_and_blank_is_no(
    take_home_service: TakeHomeService, answer: int | None, expected: int
) -> None:
    assert _eligible_spouse(take_home_service, answer) == expected


@pytest.mark.parametrize(
    ("answer", "line_answer", "expected"),
    [(1, 0, 0), (1, 1, 1), (0, 1, 0), (None, 1, 0), (None, 0, 0)],
)
def test_line_38101_narrows_the_t1_answer_and_never_widens_it(
    take_home_service: TakeHomeService, answer: int | None, line_answer: int, expected: int
) -> None:
    assert _eligible_spouse(take_home_service, answer, line_answer) == expected


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _eligible_spouse(take_home_service, 1, 2)


def test_the_input_part_declares_the_optional_answer_with_no_default() -> None:
    part = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_6_line_38101_inputs.yaml").read_text(encoding="utf-8")
    )

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert {key: declaration[key] for key in ("name", "reference", "required", "default")} == {
        "name": LINE_ANSWER,
        "reference": "38101",
        "required": False,
        "default": None,
    }


@pytest.mark.parametrize(
    "identifier",
    [
        LINE_ANSWER,
        "ca-qc/cwb_eligible_spouse_checked_line_38101",
        "ca-qc/cwb_spouse_or_common_law_partner",
        ELIGIBLE_SPOUSE,
    ],
)
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)
