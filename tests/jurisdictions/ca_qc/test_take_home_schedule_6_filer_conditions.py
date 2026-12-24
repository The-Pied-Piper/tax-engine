"""Quebec Schedule 6 (5005-S6, 2025): the filer's own conditions for claiming the Canada workers
benefit, as the real parts wire them.

Each condition is an optional answer, a count that is 1 for yes (the filer fails the condition) and
0 for no, checked by `ca/yes_or_no_count`, which refuses a count above 1; a request that gives none
is read as 0. Line 28 is zero when one is yes (see `end_to_end/test_schedule_6.py`).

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

INPUT_PART = "schedule_6_filer_conditions_inputs.yaml"
LINE_PART = "schedule_6_filer_conditions.yaml"
FORM = "ca-qc/schedule_6"
CONDITIONS = (
    "ca-qc/cwb_filer_not_resident_throughout_year",
    "ca-qc/cwb_filer_full_time_student_without_eligible_dependant",
    "ca-qc/cwb_filer_confined_90_days",
    "ca-qc/cwb_filer_exempt_from_income_tax",
    "ca-qc/cwb_filer_died_on_or_before_june_30",
)
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = (
    f"form:\n  name: {FORM}\n  required: true\n  exports:\n"
    + "".join(f"    - {name}_checked\n" for name in CONDITIONS)
    + "capabilities: []\n"
)


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _checked(take_home_service: TakeHomeService, name: str, answer: int | None) -> int:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(name), answer))
    worksheets = take_home_service(HEADER, FORM_PART, INPUT_PART, LINE_PART).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value = sheet.get(quebec_kinds().kind(f"{name}_checked")).value
    assert isinstance(value, int)
    return value


def test_the_input_part_declares_each_optional_answer_with_no_default() -> None:
    part = _part(INPUT_PART)

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    assert [
        {key: declaration[key] for key in ("name", "required", "default")}
        for declaration in part["inputs"]
    ] == [{"name": name, "required": False, "default": None} for name in CONDITIONS]


def test_the_line_part_is_one_yes_or_no_check_per_condition_that_reads_a_blank_as_0() -> None:
    part = _part(LINE_PART)

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert [
        (step["name"], step["consumes"], step["blank"], step["produces"])
        for step in part["capabilities"]
    ] == [
        (
            "ca/yes_or_no_count",
            {"count": name},
            {"count": "0"},
            {"output": f"{name}_checked"},
        )
        for name in CONDITIONS
    ]


@pytest.mark.parametrize(
    "name", [f"{name}{suffix}" for name in CONDITIONS for suffix in ("", "_checked")]
)
def test_the_kinds_are_registered_non_negative_counts(name: str) -> None:
    kind = quebec_kinds().kind(name)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)


@pytest.mark.parametrize("name", CONDITIONS)
@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_a_blank_answer_is_read_as_0(
    take_home_service: TakeHomeService, name: str, answer: int | None, expected: int
) -> None:
    assert _checked(take_home_service, name, answer) == expected


@pytest.mark.parametrize("name", CONDITIONS)
def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService, name: str) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, name, 2)
