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

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds

FORM = "ca-qc/schedule_6"
ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_ANSWER = "ca-qc/cwb_eligible_spouse_line_38101"
ELIGIBLE_SPOUSE = "ca-qc/cwb_eligible_spouse"
CONDITIONS = (
    "ca-qc/cwb_partner_separate_and_apart_90_days",
    "ca-qc/cwb_partner_not_resident_throughout_year",
    "ca-qc/cwb_partner_full_time_student_more_than_13_weeks",
    "ca-qc/cwb_partner_confined_90_days",
    "ca-qc/cwb_partner_exempt_from_income_tax",
    "ca-qc/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death",
    "ca-qc/cwb_partner_died_after_june_30_other_partner_on_december_31",
)
STUDENT = CONDITIONS[2]
DIED_ANSWER = "ca-qc/cwb_partner_died_on_or_before_june_30"
DEPENDANT_ANSWER = "ca-qc/cwb_eligible_dependant_line_38100"
PARENT_OF_A_CHILD = "ca/parent_of_a_child"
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
    take_home_service: TakeHomeService,
    answer: int | None = None,
    line_answer: int | None = None,
    died_answer: int | None = None,
    failed_condition: str | None = None,
    dependant_answer: int | None = None,
) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    if line_answer is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_ANSWER), line_answer))
    if died_answer is not None:
        given.append(Artifact(quebec_kinds().kind(DIED_ANSWER), died_answer))
    if failed_condition is not None:
        given.append(Artifact(quebec_kinds().kind(failed_condition), 1))
    if dependant_answer is not None:
        given.append(Artifact(quebec_kinds().kind(DEPENDANT_ANSWER), dependant_answer))
        given.append(Artifact(quebec_kinds().kind(PARENT_OF_A_CHILD), dependant_answer))
    worksheets = take_home_service(
        HEADER,
        FORM_PART,
        "schedule_6_line_38101_inputs.yaml",
        "schedule_6_line_38101.yaml",
        "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
        "schedule_6_partner_died_on_or_before_june_30.yaml",
        "schedule_6_eligible_spouse_conditions_inputs.yaml",
        "schedule_6_eligible_spouse_conditions.yaml",
        "schedule_6_line_38100_inputs.yaml",
        "schedule_6_line_38100.yaml",
        "schedule_6_eligible_dependant_conditions_inputs.yaml",
        "schedule_6_eligible_dependant_conditions.yaml",
        "schedule_6_eligible_dependant.yaml",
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


@pytest.mark.parametrize(("died_answer", "expected"), [(None, 1), (0, 1), (1, 0)])
def test_a_partner_who_died_on_or_before_june_30_is_not_an_eligible_spouse(
    take_home_service: TakeHomeService, died_answer: int | None, expected: int
) -> None:
    assert _eligible_spouse(take_home_service, 1, None, died_answer) == expected


@pytest.mark.parametrize("condition", CONDITIONS)
def test_a_spouse_who_fails_a_printed_condition_is_not_an_eligible_spouse(
    take_home_service: TakeHomeService, condition: str
) -> None:
    assert _eligible_spouse(take_home_service, 1, None, None, condition) == 0


def test_a_student_spouse_with_an_eligible_dependant_is_an_eligible_spouse(
    take_home_service: TakeHomeService,
) -> None:
    assert _eligible_spouse(take_home_service, 1, None, None, STUDENT, 1) == 1


def test_an_eligible_dependant_does_not_excuse_another_failed_condition_of_the_spouse(
    take_home_service: TakeHomeService,
) -> None:
    other = "ca-qc/cwb_partner_confined_90_days"

    assert _eligible_spouse(take_home_service, 1, None, None, other, 1) == 0
