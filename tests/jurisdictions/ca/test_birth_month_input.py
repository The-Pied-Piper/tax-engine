"""T1 (5006-R, 2025) input `ca/birth_month`: the month of the filer's date of birth.

The T1 asks for the date of birth in "Step 1 - Identification and other information" (guide 5000-G:
"Enter your date of birth in the "Step 1 - Identification and other information" area on page 1 of
your return."). The engine takes the year (`ca/birth_year`) and now also the month, optional, for
Schedule 8 Part 2 line A conditions a) and f), which count months from the month of birth. The T1
form owns both and exports both. A month outside 1 to 12 is refused by Schedule 8 line A (see
`test_take_home_schedule_8_line_a.py`); the kind itself only refuses a negative count.
"""

from __future__ import annotations

from typing import Any

import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_MONTH
from tests.federal_forms import FEDERAL_FORMS

FORM = FEDERAL_FORMS / "t1_lines_copied_by_provinces"
BASIS = (
    'Enter your date of birth in the "Step 1 - Identification and other information" area on '
    "page 1 of your return."
)


def load(name: str) -> dict[str, Any]:
    part = yaml.safe_load((FORM / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_inputs_part_declares_the_year_and_then_the_optional_month_of_birth() -> None:
    part = load("t1_lines_copied_by_provinces_birth_year_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca/t1_lines_copied_by_provinces"}
    assert part["inputs"] == [
        {
            "name": "ca/birth_year",
            "title": "Year of birth",
            "required": False,
            "default": None,
            "basis": BASIS,
        },
        {
            "name": "ca/birth_month",
            "title": "Month of birth",
            "required": False,
            "default": None,
            "basis": BASIS,
        },
    ]


def test_the_form_exports_the_month_beside_the_year() -> None:
    exports = load("t1_lines_copied_by_provinces.yaml")["form"]["exports"]

    assert exports.index("ca/birth_month") == exports.index("ca/birth_year") + 1


def test_the_kind_is_a_non_negative_count() -> None:
    assert isinstance(BIRTH_MONTH, CountKind)
    assert BIRTH_MONTH.identifier == "ca/birth_month"
    assert BIRTH_MONTH.non_negative
