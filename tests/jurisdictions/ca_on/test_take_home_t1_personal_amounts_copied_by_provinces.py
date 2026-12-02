"""The T1 form of the personal amounts the provinces copy: its declaration and exports."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = (
    FEDERAL_FORMS
    / "t1_personal_amounts_copied_by_provinces"
    / "t1_personal_amounts_copied_by_provinces.yaml"
)


def test_the_form_is_required_has_the_t1_title_and_exports_its_lines() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {
        "name": "ca/t1_personal_amounts_copied_by_provinces",
        "title": "T1 Income Tax and Benefit Return",
        "required": True,
        "exports": [
            "ca/basic_personal_amount",
            "ca/age_amount",
            "ca/age_income_over_threshold",
            "ca/age_amount_claimed",
            "ca/canada_employment_amount",
        ],
    }
    assert part["capabilities"] == []
