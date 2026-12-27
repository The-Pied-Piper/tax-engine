"""Quebec Schedule 6 (5005-S6, 2025) "had an eligible dependant" ("An eligible dependant is a person
who ... was under 19 years of age and lived with you on December 31"; line 38100 "Do you have an
eligible dependant? 1 Yes or 2 No"), as the real Quebec manifest parts wire it.

The count is 1 only with a child (the T1's parent answer of yes, or a partner's, custody and control
or kinship child), a yes on line 38100, which follows the parent answer when left out, and none of
the printed conditions that rule the dependant out. The manifest parts are loaded from the package;
the header and the form's export are made up here.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds

FORM = "ca-qc/schedule_6"
ELIGIBLE_DEPENDANT = "ca-qc/cwb_eligible_dependant"
PARENT_OF_A_CHILD = "ca/parent_of_a_child"
LINE_38100 = "ca-qc/cwb_eligible_dependant_line_38100"
CONDITIONS = (
    "ca-qc/cwb_dependant_custody_and_control_child",
    "ca-qc/cwb_dependant_kinship_child",
    "ca-qc/cwb_dependant_eligible_for_cwb",
    "ca-qc/cwb_dependant_died_after_june_30_not_living_with_you",
    "ca-qc/cwb_dependant_not_living_with_you_on_december_31",
    "ca-qc/cwb_dependant_died_on_or_before_june_30",
    "ca-qc/cwb_dependant_19_or_older_on_december_31",
    "ca-qc/cwb_dependant_partner_child",
)
PARTS = (
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
    *T1_BIRTH_YEAR_PARTS,
)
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
        - {ELIGIBLE_DEPENDANT}
    capabilities: []
    """)


def _count(take_home_service: TakeHomeService, parent: int | None, answers: dict[str, int]) -> int:
    kinds = quebec_kinds()
    given: list[Artifact[Any]] = [
        Artifact(kinds.kind(name), value) for name, value in answers.items()
    ]
    if parent is not None:
        given.append(Artifact(kinds.kind(PARENT_OF_A_CHILD), parent))
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value = sheet.get(kinds.kind(ELIGIBLE_DEPENDANT)).value
    assert isinstance(value, int)
    return value


@pytest.mark.parametrize(
    ("parent", "answers", "expected"),
    [
        (None, {}, 0),
        (1, {}, 1),
        (1, {LINE_38100: 0}, 0),
        (0, {LINE_38100: 1}, 0),
        (0, {"ca-qc/cwb_dependant_custody_and_control_child": 1}, 1),
        (None, {"ca-qc/cwb_dependant_kinship_child": 1}, 1),
        (0, {"ca-qc/cwb_dependant_partner_child": 1}, 1),
        (0, {"ca-qc/cwb_dependant_custody_and_control_child": 0}, 0),
    ],
)
def test_the_count_needs_a_child_and_a_yes_on_line_38100(
    take_home_service: TakeHomeService, parent: int | None, answers: dict[str, int], expected: int
) -> None:
    assert _count(take_home_service, parent, answers) == expected


@pytest.mark.parametrize("condition", CONDITIONS[2:7])
def test_a_dependant_who_fails_a_printed_condition_is_not_an_eligible_dependant(
    take_home_service: TakeHomeService, condition: str
) -> None:
    assert _count(take_home_service, 1, {condition: 1}) == 0


def test_the_part_reads_the_parent_answer_line_38100_and_each_condition() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / "schedule_6_eligible_dependant.yaml").read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    parent_step, flag_step = part["capabilities"]
    assert parent_step["name"] == "core/first_record_count"
    assert parent_step["consumes"] == {
        "records": "ca/t1_lines_copied_by_provinces.parent_of_a_child_checked"
    }
    assert parent_step["produces"] == {"output": "ca-qc/cwb_parent_of_a_child"}
    assert flag_step["name"] == "ca/count_by_conditions"
    assert flag_step["params"] == {"conditions": "ca-qc/cwb_eligible_dependant_conditions"}
    assert flag_step["consumes"] == {
        "counts": [
            "ca-qc/cwb_parent_of_a_child",
            "ca-qc/cwb_eligible_dependant_checked_line_38100",
            *(f"{condition}_checked" for condition in CONDITIONS),
        ],
        "amounts": [],
    }
    assert flag_step["produces"] == {"output": ELIGIBLE_DEPENDANT}
