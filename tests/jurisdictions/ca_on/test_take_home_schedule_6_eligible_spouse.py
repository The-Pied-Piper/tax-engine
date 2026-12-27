"""Whether the filer had an eligible spouse, as Schedule 6 (5000-S6, 2025) asks it on line 38101:
"Do you have an eligible spouse? 1 Yes or 2 No".

An eligible spouse is narrower than a spouse or common-law partner, so the line has its own optional
answer (1 or 0, checked, a blank read as the T1's spouse or common-law partner answer). The count is
1 only with both. The manifest parts are loaded from the package; the header and the form's export
are made up here.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

CONDITIONS = (
    "ca/cwb_partner_separate_and_apart_90_days",
    "ca/cwb_partner_not_resident_throughout_year",
    "ca/cwb_partner_full_time_student_more_than_13_weeks",
    "ca/cwb_partner_confined_90_days",
    "ca/cwb_partner_exempt_from_income_tax",
    "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death",
    "ca/cwb_partner_died_after_june_30_other_partner_on_december_31",
)
STUDENT = CONDITIONS[2]
SPOUSE_RECORDS = (
    "ca/t1_lines_copied_by_provinces.spouse_or_common_law_partner_on_december_31_checked"
)
PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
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
        - ca/cwb_eligible_spouse
    """)


def eligible_spouse(
    take_home_service: TakeHomeService,
    spouse: int | None,
    line_38101: int | None,
    died_on_or_before_june_30: int | None = None,
    failed_condition: str | None = None,
    parent_of_a_child: int | None = None,
) -> int:
    kinds = bundled_kinds()
    given = [
        Artifact(kinds.kind(name), value)
        for name, value in (
            ("ca/spouse_or_common_law_partner_on_december_31", spouse),
            ("ca/cwb_eligible_spouse_line_38101", line_38101),
            ("ca/cwb_partner_died_on_or_before_june_30", died_on_or_before_june_30),
            ("ca/parent_of_a_child", parent_of_a_child),
        )
        if value is not None
    ]
    if failed_condition is not None:
        given.append(Artifact(kinds.kind(failed_condition), 1))
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    value = sheet.get(kinds.kind("ca/cwb_eligible_spouse")).value
    assert isinstance(value, int)
    return value


@pytest.mark.parametrize(
    ("spouse", "line_38101", "expected"),
    [
        (None, None, 0),
        (0, None, 0),
        (1, None, 1),
        (1, 1, 1),
        (1, 0, 0),
        (0, 1, 0),
        (None, 1, 0),
    ],
)
def test_the_eligible_spouse_needs_a_spouse_and_a_yes_on_line_38101(
    take_home_service: TakeHomeService, spouse: int | None, line_38101: int | None, expected: int
) -> None:
    assert eligible_spouse(take_home_service, spouse, line_38101) == expected


@pytest.mark.parametrize(("died_on_or_before_june_30", "expected"), [(None, 1), (0, 1), (1, 0)])
def test_a_partner_who_died_on_or_before_june_30_is_not_an_eligible_spouse(
    take_home_service: TakeHomeService, died_on_or_before_june_30: int | None, expected: int
) -> None:
    assert eligible_spouse(take_home_service, 1, None, died_on_or_before_june_30) == expected


@pytest.mark.parametrize("condition", CONDITIONS)
def test_a_spouse_who_fails_a_printed_condition_is_not_an_eligible_spouse(
    take_home_service: TakeHomeService, condition: str
) -> None:
    assert eligible_spouse(take_home_service, 1, None, None, condition) == 0


def test_a_student_spouse_with_an_eligible_dependant_is_an_eligible_spouse(
    take_home_service: TakeHomeService,
) -> None:
    assert eligible_spouse(take_home_service, 1, None, None, STUDENT, parent_of_a_child=1) == 1


def test_an_eligible_dependant_does_not_excuse_another_failed_condition_of_the_spouse(
    take_home_service: TakeHomeService,
) -> None:
    other = "ca/cwb_partner_confined_90_days"

    assert eligible_spouse(take_home_service, 1, None, None, other, parent_of_a_child=1) == 0


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((FEDERAL_FORMS / "schedule_6" / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_narrows_the_t1_answer_by_the_checked_line_38101_answer() -> None:
    spouse, count = _part("schedule_6_eligible_spouse.yaml")["capabilities"]

    assert spouse["name"] == "core/first_record_count"
    assert spouse["consumes"] == {"records": SPOUSE_RECORDS}
    assert spouse["produces"] == {"output": "ca/cwb_spouse_or_common_law_partner"}
    assert count["name"] == "ca/count_by_conditions"
    assert count["params"] == {"conditions": "ca/cwb_eligible_spouse_conditions"}
    assert count["consumes"] == {
        "counts": [
            "ca/cwb_spouse_or_common_law_partner",
            "ca/cwb_eligible_spouse_checked_line_38101",
            "ca/cwb_partner_died_on_or_before_june_30_checked",
            *(f"{condition}_checked" for condition in CONDITIONS),
            "ca/cwb_eligible_dependant",
        ],
        "amounts": [],
    }
    assert count["produces"] == {"output": "ca/cwb_eligible_spouse"}
