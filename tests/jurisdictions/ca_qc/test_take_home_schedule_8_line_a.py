"""Quebec Schedule 8 (5005-S8, 2025) Part 1 line A, as the Quebec manifest part builds it: the
federal line A's steps without the turn-70 pair (Quebec's form has no such condition), the 73 or
older count from Quebec's own dataset, and line A the lesser of the typed months with the
whole-year conditions applied and the months after the month of birth. The figures are tested
through the form in `end_to_end/test_schedule_8.py`.
"""

from __future__ import annotations

from typing import Any

import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS

PART = "schedule_8_line_a.yaml"
BIRTH_RECORDS = "ca/t1_lines_copied_by_provinces"


def conditions_step(title: str, family: str, flag: str, blank: str = "pass_on") -> dict[str, Any]:
    return {
        "name": "ca/count_by_conditions",
        "title": title,
        "params": {"conditions": family},
        "consumes": {"counts": ["ca/schedule_8_birth_year"], "amounts": []},
        "blank": {"counts": blank},
        "produces": {"output": flag},
    }


def test_the_part_has_one_step_for_each_condition_and_ends_at_line_a() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-qc/schedule_8"}
    assert part["capabilities"] == [
        {
            "name": "core/count_at_most_figure",
            "title": "Typed months, at most the 12 months of a year",
            "params": {"maximum": "ca/cpp_months_in_a_year"},
            "consumes": {"count": "ca/cpp_months"},
            "produces": {"output": "ca/cpp_months_checked"},
        },
        {
            "name": "core/first_record_count",
            "title": "Year of birth",
            "consumes": {"records": f"{BIRTH_RECORDS}.birth_year"},
            "blank": {"records": {"ca/birth_year": "pass_on"}},
            "produces": {"output": "ca/schedule_8_birth_year"},
        },
        {
            "name": "core/first_record_count",
            "title": "Month of birth",
            "consumes": {"records": f"{BIRTH_RECORDS}.birth_month"},
            "optional": {"records": "ca/birth_month"},
            "blank": {"records": {"ca/birth_month": "pass_on"}},
            "produces": {"output": "ca/schedule_8_birth_month"},
        },
        conditions_step(
            "Not yet 18 in any month of the year",
            "ca/cpp_not_under_18_all_year_conditions",
            "ca/cpp_not_under_18_all_year",
        ),
        conditions_step(
            "73 or older at the end of the year",
            "ca-qc/qpp_not_73_or_older_conditions",
            "ca/cpp_not_70_or_older_all_year",
        ),
        conditions_step(
            "Turned 18 in the year",
            "ca/cpp_turned_18_in_year_conditions",
            "ca/cpp_turned_18_in_year",
            blank="0",
        ),
        {
            "name": "ca/months_after_birth_month",
            "title": "Months in the year after the month you turned 18",
            "consumes": {
                "flag": "ca/cpp_turned_18_in_year",
                "year": "ca/schedule_8_birth_year",
                "month": "ca/schedule_8_birth_month",
                "typed": "ca/cpp_months_checked",
            },
            "blank": {"year": "compute", "month": "compute"},
            "produces": {"output": "ca/cpp_months_after_birth_month"},
        },
        {
            "name": "core/multiply_counts",
            "title": "Typed months with the whole-year conditions applied",
            "consumes": {
                "counts": [
                    "ca/cpp_months_checked",
                    "ca/cpp_not_under_18_all_year",
                    "ca/cpp_not_70_or_older_all_year",
                ]
            },
            "blank": {
                "ca/cpp_not_under_18_all_year": "1",
                "ca/cpp_not_70_or_older_all_year": "1",
            },
            "produces": {"output": "ca/cpp_months_by_whole_year_conditions"},
        },
        {
            "name": "core/lesser_of_counts",
            "title": "Number of months that QPP applied",
            "reference": "A",
            "unit": "core/months",
            "consumes": {
                "counts": [
                    "ca/cpp_months_by_whole_year_conditions",
                    "ca/cpp_months_after_birth_month",
                ]
            },
            "produces": {"output": "ca/cpp_months_line_a"},
        },
    ]
