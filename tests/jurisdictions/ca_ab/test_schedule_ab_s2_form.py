"""The Alberta form `ca-ab/schedule_ab_s2` (Schedule AB(S2), CRA 5009-S2, 2025): its form part and
the inputs it asks for.

Form text (CRA 5009-s2-25e.txt): "Schedule AB(S2) / Provincial Amounts Transferred from your Spouse
or Common-Law Partner". Every figure the schedule asks for is one the spouse or common-law partner
entered on their own Form AB428 or return, so each is an optional input of this form, read as 0 when
the request leaves it out. Line 11 ("Enter this amount on line 58640 of your Form AB428") is the
form's one export; Form AB428 line 42 reads it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_ab
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ab.support import alberta_kinds
from tests.kinds import non_negative

PARTS = Path(tax_engine.jurisdictions.ca_ab.__file__).parent / "manifests" / "2025"
LINE_11 = "ca-ab/schedule_ab_s2_amounts_transferred_line_11"
INPUTS = [
    "ca-ab/schedule_ab_s2_age_amount_line_1_input",
    "ca-ab/schedule_ab_s2_pension_income_amount_line_2_input",
    "ca-ab/schedule_ab_s2_disability_amount_line_3_input",
    "ca-ab/schedule_ab_s2_taxable_income_line_5_input",
    "ca-ab/schedule_ab_s2_ab428_tax_line_5_input",
    "ca-ab/schedule_ab_s2_amount_line_6_input",
    "ca-ab/schedule_ab_s2_amount_line_7_input",
    "ca-ab/schedule_ab_s2_amount_line_8_input",
]


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_required_and_exports_line_11() -> None:
    assert _part("schedule_ab_s2.yaml")["form"] == {
        "name": "ca-ab/schedule_ab_s2",
        "title": "Schedule AB(S2)",
        "required": True,
        "exports": [LINE_11],
    }


def test_line_11_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = alberta_kinds().kind(LINE_11)

    assert isinstance(kind, AmountKind)
    assert kind.value_type.__name__ == "Decimal"
    assert non_negative(kind)


def test_the_inputs_are_the_spouses_figures_optional_and_read_as_0_when_left_out() -> None:
    part = _part("schedule_ab_s2_inputs.yaml")

    assert part["form"] == {"name": "ca-ab/schedule_ab_s2"}
    assert [each["name"] for each in part["inputs"]] == INPUTS
    # Line 5's two figures stay blank: the step refuses the one the form needs and is missing.
    blank = {INPUTS[3], INPUTS[4]}
    assert all(
        each["required"] is False and each["default"] == (None if each["name"] in blank else "0")
        for each in part["inputs"]
    )
