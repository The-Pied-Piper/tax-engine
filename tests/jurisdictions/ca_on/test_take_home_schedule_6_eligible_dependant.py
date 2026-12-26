"""Schedule 6 (5000-S6, 2025) "had an eligible dependant" ("An eligible dependant is a person who
... was under 19 years of age and lived with you on December 31"; line 38100 "Do you have an
eligible dependant? 1 Yes or 2 No"), as the real manifest parts wire it.

The count is 1 only with the T1's parent answer of yes and a yes on line 38100, which follows the
parent answer when left out. The manifest parts are loaded from the package; the header and the
form's export are made up here.
"""

from __future__ import annotations

from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.other_inputs import PARENT_OF_A_CHILD
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca/schedule_6
      required: true
      exports:
        - ca/cwb_eligible_dependant
    """)


@pytest.mark.parametrize(
    ("parent", "line_38100", "expected"),
    [(None, None, 0), (0, None, 0), (1, None, 1), (1, 1, 1), (1, 0, 0), (0, 1, 0), (None, 1, 0)],
)
def test_a_parent_who_does_not_answer_no_on_line_38100_has_an_eligible_dependant(
    take_home_service: TakeHomeService, parent: int | None, line_38100: int | None, expected: int
) -> None:
    kinds = bundled_kinds()
    given = [
        Artifact(kind, value)
        for kind, value in (
            (PARENT_OF_A_CHILD, parent),
            (kinds.kind("ca/cwb_eligible_dependant_line_38100"), line_38100),
        )
        if value is not None
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]

    assert sheet.get(kinds.kind("ca/cwb_eligible_dependant")).value == expected


@pytest.mark.parametrize(
    ("parent", "answers", "expected"),
    [
        (0, {"ca/cwb_dependant_custody_and_control_child": 1}, 1),
        (None, {"ca/cwb_dependant_kinship_child": 1}, 1),
        (0, {"ca/cwb_dependant_partner_child": 1}, 1),
        (0, {"ca/cwb_dependant_custody_and_control_child": 0}, 0),
        (1, {"ca/cwb_dependant_eligible_for_cwb": 1}, 0),
        (1, {"ca/cwb_dependant_died_after_june_30_not_living_with_you": 1}, 0),
        (1, {"ca/cwb_dependant_not_living_with_you_on_december_31": 1}, 0),
        (1, {"ca/cwb_dependant_died_on_or_before_june_30": 1}, 0),
        (
            0,
            {
                "ca/cwb_dependant_custody_and_control_child": 1,
                "ca/cwb_dependant_19_or_older_on_december_31": 1,
            },
            0,
        ),
        (0, {"ca/cwb_dependant_kinship_child": 1, "ca/cwb_dependant_eligible_for_cwb": 1}, 0),
        (1, {"ca/cwb_dependant_eligible_for_cwb": 0}, 1),
    ],
)
def test_a_custody_or_kinship_child_counts_and_a_dependant_who_fails_a_condition_does_not(
    take_home_service: TakeHomeService, parent: int | None, answers: dict[str, int], expected: int
) -> None:
    kinds = bundled_kinds()
    given = [Artifact(kinds.kind(name), value) for name, value in answers.items()]
    if parent is not None:
        given.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]

    assert sheet.get(kinds.kind("ca/cwb_eligible_dependant")).value == expected


def test_the_part_reads_the_parent_answer_and_line_38100() -> None:
    path = FEDERAL_FORMS / "schedule_6" / "schedule_6_eligible_dependant.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_6"}
    parent, flag_step = part["capabilities"]
    assert parent["name"] == "core/first_record_count"
    assert parent["consumes"] == {
        "records": "ca/t1_lines_copied_by_provinces.parent_of_a_child_checked"
    }
    assert parent["produces"] == {"output": "ca/cwb_parent_of_a_child"}
    assert flag_step["name"] == "ca/count_by_conditions"
    assert flag_step["params"] == {"conditions": "ca/cwb_eligible_dependant_conditions"}
    assert flag_step["consumes"] == {
        "counts": [
            "ca/cwb_parent_of_a_child",
            "ca/cwb_eligible_dependant_checked_line_38100",
            "ca/cwb_dependant_custody_and_control_child_checked",
            "ca/cwb_dependant_kinship_child_checked",
            "ca/cwb_dependant_eligible_for_cwb_checked",
            "ca/cwb_dependant_died_after_june_30_not_living_with_you_checked",
            "ca/cwb_dependant_not_living_with_you_on_december_31_checked",
            "ca/cwb_dependant_died_on_or_before_june_30_checked",
            "ca/cwb_dependant_19_or_older_on_december_31_checked",
            "ca/cwb_dependant_partner_child_checked",
        ],
        "amounts": [],
    }
    assert flag_step["produces"] == {"output": "ca/cwb_eligible_dependant"}
