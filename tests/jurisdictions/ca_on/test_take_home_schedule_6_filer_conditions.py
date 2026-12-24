"""Schedule 6 (5000-S6, 2025): the filer's own conditions for claiming the Canada workers benefit,
as the real manifest parts wire them.

Each condition is an optional answer, a count that is 1 for yes (the filer fails the condition) and
0 for no, checked by `ca/yes_or_no_count`, which refuses a count above 1; a request that gives none
is read as 0. `ca/cwb_filer_meets_conditions` is 1 only when no answer is yes. The manifest parts
are loaded from the package; the header and the form's export are made up here.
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
from tests.federal_forms import FEDERAL_FORMS
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

PARTS = (
    "schedule_6_filer_conditions_inputs.yaml",
    "schedule_6_filer_conditions.yaml",
    "schedule_6_filer_conditions_met.yaml",
)
CONDITIONS = (
    "ca/cwb_filer_not_resident_throughout_year",
    "ca/cwb_filer_full_time_student_without_eligible_dependant",
    "ca/cwb_filer_confined_90_days",
    "ca/cwb_filer_exempt_from_income_tax",
    "ca/cwb_filer_died_on_or_before_june_30",
)
MEETS = "ca/cwb_filer_meets_conditions"
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = f"form:\n  name: ca/schedule_6\n  required: true\n  exports:\n    - {MEETS}\n"


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((FEDERAL_FORMS / "schedule_6" / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _meets(take_home_service: TakeHomeService, answers: dict[str, int]) -> int:
    kinds = bundled_kinds()
    given = [Artifact(kinds.kind(name), answer) for name, answer in answers.items()]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    value = sheet.get(kinds.kind(MEETS)).value
    assert isinstance(value, int)
    return value


def test_the_input_part_declares_each_optional_answer_with_no_default() -> None:
    part = _part(PARTS[0])

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca/schedule_6"}
    assert [
        {key: declaration[key] for key in ("name", "required", "default")}
        for declaration in part["inputs"]
    ] == [{"name": name, "required": False, "default": None} for name in CONDITIONS]


def test_the_check_part_is_one_yes_or_no_check_per_condition_that_reads_a_blank_as_0() -> None:
    part = _part(PARTS[1])

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca/schedule_6"}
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


def test_the_met_part_counts_the_checked_answers_against_the_conditions_dataset() -> None:
    part = _part(PARTS[2])

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca/schedule_6"}
    (step,) = part["capabilities"]
    assert step["name"] == "ca/count_by_conditions"
    assert step["params"] == {"conditions": "ca/cwb_filer_conditions"}
    assert step["consumes"] == {
        "counts": [f"{name}_checked" for name in CONDITIONS],
        "amounts": [],
    }
    assert step["produces"] == {"output": MEETS}


def test_a_filer_who_gives_no_answer_meets_the_conditions(
    take_home_service: TakeHomeService,
) -> None:
    assert _meets(take_home_service, {}) == 1


@pytest.mark.parametrize("name", CONDITIONS)
def test_a_yes_to_any_one_condition_fails_them(
    take_home_service: TakeHomeService, name: str
) -> None:
    assert _meets(take_home_service, {name: 1}) == 0


@pytest.mark.parametrize("name", CONDITIONS)
def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService, name: str) -> None:
    with pytest.raises(InputAboveBoundError):
        _meets(take_home_service, {name: 2})
