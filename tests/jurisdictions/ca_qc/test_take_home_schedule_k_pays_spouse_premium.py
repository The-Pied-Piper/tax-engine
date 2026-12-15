"""Schedule K (2025) Part C, the choice to pay the spouse's premium, checked, as the real parts
wire it.

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C: "If you wish to pay your spouse's premium,
complete lines 91 through 97". The answer is an optional count, 1 for yes and 0 for no, read as 0
when left out; `ca/yes_or_no_count` checks it and refuses a count above 1, as line 64 does.

The real input part and checking part are composed under a test-local header and form declaration
over the Quebec package list of `support.py`.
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

INPUT_PART = QUEBEC_PARTS / "tp1_schedule_k_pays_spouse_premium_input.yaml"
CHECK_PART = QUEBEC_PARTS / "tp1_schedule_k_pays_spouse_premium.yaml"
FORM = "ca-qc/tp1_schedule_k"
ANSWER = "ca-qc/schedule_k_pays_spouse_premium"
CHECKED = "ca-qc/schedule_k_pays_spouse_premium_checked"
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


def _checked(take_home_service: TakeHomeService, answer: int | None = None) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    worksheets = take_home_service(
        HEADER, FORM_PART, *(part.name for part in (INPUT_PART, CHECK_PART))
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets[FORM]
    value: int = sheet.get(quebec_kinds().kind(CHECKED)).value
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_the_checked_answer_is_0_when_left_out_or_no_and_1_when_yes(
    take_home_service: TakeHomeService, answer: int | None, expected: int
) -> None:
    assert _checked(take_home_service, answer) == expected


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, 2)


def test_the_part_is_one_yes_or_no_check() -> None:
    part = yaml.safe_load(CHECK_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "ca/yes_or_no_count",
        "title": "Pays the spouse's premium, checked",
        "consumes": {"count": ANSWER},
        "blank": {"count": "pass_on"},
        "produces": {"output": CHECKED},
    }


def test_the_checked_kind_is_a_registered_non_negative_count() -> None:
    kind = quebec_kinds().kind(CHECKED)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)
