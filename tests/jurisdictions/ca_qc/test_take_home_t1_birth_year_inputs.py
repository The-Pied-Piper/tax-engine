"""5005-R (2025) Step 1 inputs, as the Quebec take-home manifest part declares them: the filer's
year of birth, the federal count `ca/birth_year` (a shared fact), entered once on the T1 and
exported from there, and the two optional yes or no answers (a spouse or common-law partner on 31
December, a parent of a child) that the aged 19 or older test of Schedule 6 reads. A request that
leaves one out is read as blank; the lines that depend on it read that blank as 0.
"""

from __future__ import annotations

from typing import Any

import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_declares_the_birth_year_and_the_two_age_19_answers() -> None:
    part = _part("t1_birth_year_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-qc/t1_birth_year"}
    assert part["inputs"] == [
        {
            "name": "ca/birth_year",
            "title": "Year of birth",
            "required": False,
            "default": None,
            "basis": (
                'Enter your date of birth in the "Step 1 - Identification and other information" '
                "area on page 1 of your return."
            ),
        },
        {
            "name": "ca/birth_month",
            "title": "Month of birth",
            "required": False,
            "default": None,
            "basis": (
                'Enter your date of birth in the "Step 1 - Identification and other information" '
                "area on page 1 of your return."
            ),
        },
        {
            "name": "ca/spouse_or_common_law_partner_on_december_31",
            "title": (
                "Spouse or common-law partner at the end of the year, or who died during it "
                "(1 for yes, 0 for no)"
            ),
            "required": False,
            "default": None,
            "basis": (
                'T1 "Marital status on December 31": Box 1 Married or Box 2 Living common-law, '
                "or a partner who died in the year (guide TP-1.G: a spouse includes one who was "
                "your spouse at the time of their death in 2025, if you were not separated and "
                "had no new spouse on December 31); "
                'Schedule 6 (5005-S6): "you resided with your spouse or common-law partner".'
            ),
        },
        {
            "name": "ca/parent_of_a_child",
            "title": "Parent of a child (1 for yes, 0 for no)",
            "required": False,
            "default": None,
            "basis": 'Schedule 6 (5005-S6): "you resided with ... your child".',
        },
    ]


def test_the_form_exports_the_birth_year_and_supplies_the_federal_name() -> None:
    form = _part("t1_birth_year.yaml")["form"]

    assert form["name"] == "ca-qc/t1_birth_year"
    assert form["exports"] == [
        "ca/birth_year",
        "ca/birth_month",
        "ca/age_65_or_older",
        "ca/age_19_or_older",
        "ca/birth_year_checked",
        "ca/spouse_or_parent",
        "ca/spouse_or_common_law_partner_on_december_31_checked",
        "ca/parent_of_a_child_checked",
        "ca-qc/age_18_or_older",
    ]
    assert form["supplies"] == {
        "ca/t1_lines_copied_by_provinces.birth_year": "ca/birth_year",
        "ca/t1_lines_copied_by_provinces.birth_month": "ca/birth_month",
        "ca/t1_lines_copied_by_provinces.age_65_or_older": "ca/age_65_or_older",
        "ca/t1_lines_copied_by_provinces.age_19_or_older": "ca/age_19_or_older",
        "ca/t1_lines_copied_by_provinces.birth_year_checked": "ca/birth_year_checked",
        "ca/t1_lines_copied_by_provinces.spouse_or_parent": "ca/spouse_or_parent",
        "ca/t1_lines_copied_by_provinces.spouse_or_common_law_partner_on_december_31_checked": (
            "ca/spouse_or_common_law_partner_on_december_31_checked"
        ),
        "ca/t1_lines_copied_by_provinces.parent_of_a_child_checked": (
            "ca/parent_of_a_child_checked"
        ),
    }


def test_the_spouse_or_parent_part_reads_the_two_checked_answers_with_the_shared_conditions() -> (
    None
):
    part = _part("t1_birth_year_spouse_or_parent.yaml")

    assert part["form"] == {"name": "ca-qc/t1_birth_year"}
    (step,) = part["capabilities"]
    assert step["name"] == "ca/count_by_conditions"
    assert step["params"] == {"conditions": "ca/spouse_or_parent_conditions"}
    assert step["consumes"] == {
        "counts": [
            "ca/spouse_or_common_law_partner_on_december_31_checked",
            "ca/parent_of_a_child_checked",
        ],
        "amounts": [],
    }
    assert step["produces"] == {"output": "ca/spouse_or_parent"}


def test_the_age_65_part_works_out_the_flag_from_the_year_with_the_tax_year_cutoff() -> None:
    part = _part("t1_birth_year_age_65_or_older.yaml")

    assert part["form"] == {"name": "ca-qc/t1_birth_year"}
    (step,) = part["capabilities"]
    assert step["name"] == "ca/count_by_conditions"
    assert step["params"] == {"conditions": "ca-qc/age_65_or_older_conditions"}
    assert step["consumes"] == {"counts": ["ca/birth_year_checked"], "amounts": []}
    assert step["blank"] == {"counts": "pass_on"}
    assert step["produces"] == {"output": "ca/age_65_or_older"}


def test_the_age_19_part_works_out_the_flag_from_the_year_and_the_two_answers() -> None:
    part = _part("t1_birth_year_age_19_or_older.yaml")

    assert part["form"] == {"name": "ca-qc/t1_birth_year"}
    spouse, parent, flag = part["capabilities"]
    for step, consumed, checked in (
        (
            spouse,
            "ca/spouse_or_common_law_partner_on_december_31",
            "ca/spouse_or_common_law_partner_on_december_31_checked",
        ),
        (parent, "ca/parent_of_a_child", "ca/parent_of_a_child_checked"),
    ):
        assert step["name"] == "ca/yes_or_no_count"
        assert step["consumes"] == {"count": consumed}
        assert step["blank"] == {"count": "0"}
        assert step["produces"] == {"output": checked}
    assert flag["name"] == "ca/count_by_conditions"
    assert flag["params"] == {"conditions": "ca/age_19_or_older_conditions"}
    assert flag["consumes"] == {
        "counts": [
            "ca/birth_year_checked",
            "ca/spouse_or_common_law_partner_on_december_31_checked",
            "ca/parent_of_a_child_checked",
        ],
        "amounts": [],
    }
    assert flag["blank"] == {"counts": "pass_on"}
    assert flag["produces"] == {"output": "ca/age_19_or_older"}


def test_the_age_18_part_works_out_the_flag_from_the_year_and_the_two_answers() -> None:
    part = _part("t1_birth_year_age_18_or_older.yaml")

    assert part["form"] == {"name": "ca-qc/t1_birth_year"}
    (flag,) = part["capabilities"]
    assert flag["name"] == "ca/count_by_conditions"
    assert flag["params"] == {"conditions": "ca-qc/age_18_or_older_conditions"}
    assert flag["consumes"] == {
        "counts": [
            "ca/birth_year_checked",
            "ca/spouse_or_common_law_partner_on_december_31_checked",
            "ca/parent_of_a_child_checked",
        ],
        "amounts": [],
    }
    assert flag["blank"] == {"counts": "pass_on"}
    assert flag["produces"] == {"output": "ca-qc/age_18_or_older"}
