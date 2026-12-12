"""Quebec Schedule 6 (5005-S6, 2025) eligible spouse, as the real parts wire it.

Form text (CRA 5005-S6 (2025), Step 1): "Line 38101: Do you have an eligible spouse? 1 Yes or 2
No". The engine takes the answer the Quebec T1 form already asks (a spouse or common-law partner
on December 31, 1 or 0, checked once there, a blank read as 0), so no new question is asked. Lines
17, 19, 21 and 24 choose by it (see `end_to_end/test_schedule_6.py` for the figures).

The real T1 birth year parts and the eligible spouse part are composed under a test-local header
and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds

FORM = "ca-qc/schedule_6"
ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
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


def _eligible_spouse(take_home_service: TakeHomeService, answer: int | None = None) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    worksheets = take_home_service(
        HEADER, FORM_PART, "schedule_6_eligible_spouse.yaml", *T1_BIRTH_YEAR_PARTS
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


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _eligible_spouse(take_home_service, 2)
