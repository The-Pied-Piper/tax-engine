"""The step list of each Schedule NU(S2) part and its inputs: each step whole (capability,
reference, unit, params, consumes, blank, produces) apart from its title, and each input by name,
unit, required, default and whole cents (the values are in `end_to_end/test_nu428_s2.py`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu

PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nu/nu428_s2"}

# Part file -> steps in line order.
STEPS = {
    "nu428_s2_line_2.yaml": [
        {
            "name": "core/first_record_count",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.partner_age_65_or_older"},
            "blank": {"records": {"ca/partner_age_65_or_older": "pass_on"}},
            "produces": {"output": "ca-nu/nu428_s2_partner_age_65_or_older"},
        },
        {
            "name": "core/times_count",
            "reference": "2",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_s2_age_amount_line_2_input",
                "count": "ca-nu/nu428_s2_partner_age_65_or_older",
            },
            "blank": {"count": "0"},
            "produces": {"output": "ca-nu/nu428_s2_age_amount_line_2"},
        },
    ],
    "nu428_s2_line_3.yaml": [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca-nu/s2_pension_income_amount_maximum"},
            "produces": {"output": "ca-nu/nu428_s2_pension_income_amount_maximum_line_3"},
        },
        {
            "name": "core/at_most",
            "reference": "3",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nu/nu428_s2_pension_income_amount_line_3_input",
                "bound": "ca-nu/nu428_s2_pension_income_amount_maximum_line_3",
            },
            "produces": {"output": "ca-nu/nu428_s2_pension_income_amount_line_3"},
        },
    ],
    "nu428_s2_line_6.yaml": [
        {
            "name": "core/sum",
            "reference": "6",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nu/nu428_s2_young_children_amount_line_1",
                    "ca-nu/nu428_s2_age_amount_line_2",
                    "ca-nu/nu428_s2_pension_income_amount_line_3",
                    "ca-nu/nu428_s2_disability_amount_line_4",
                    "ca-nu/nu428_s2_tuition_amount_line_5",
                ]
            },
            "produces": {"output": "ca-nu/nu428_s2_transferable_amounts_line_6"},
        },
        {
            "name": "ca/amount_needing_a_figure",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nu/nu428_s2_transferable_amounts_line_6",
                "first": "ca-nu/nu428_s2_spouse_taxable_income_line_7_input",
                "second": "ca-nu/nu428_s2_spouse_tax_line_7_input",
            },
            "blank": {"first": "compute", "second": "compute"},
            "produces": {"output": "ca-nu/nu428_s2_transferable_amounts_checked_line_6"},
        },
    ],
    "nu428_s2_line_7.yaml": [
        {
            "name": "ca/amount_or_divided_by_rate",
            "reference": "7",
            "unit": "ca/cad",
            "params": {"limit": "ca-nu/s2_spouse_income_limit"},
            "consumes": {
                "amount": "ca-nu/nu428_s2_spouse_taxable_income_line_7_input",
                "dividend": "ca-nu/nu428_s2_spouse_tax_line_7_input",
            },
            "blank": {"amount": "compute", "dividend": "compute"},
            "produces": {"output": "ca-nu/nu428_s2_spouse_income_line_7"},
        }
    ],
    "nu428_s2_line_11.yaml": [
        {
            "name": "ca/figure_needed_for_amount",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nu/nu428_s2_transferable_amounts_checked_line_6",
                "figure": "ca-nu/nu428_s2_line_8_input",
            },
            "blank": {"figure": "compute"},
            "produces": {"output": "ca-nu/nu428_s2_line_8_checked"},
        },
        {
            "name": "ca/figure_needed_for_amount",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nu/nu428_s2_transferable_amounts_checked_line_6",
                "figure": "ca-nu/nu428_s2_line_9_input",
            },
            "blank": {"figure": "compute"},
            "produces": {"output": "ca-nu/nu428_s2_line_9_checked"},
        },
        {
            "name": "ca/figure_needed_for_amount",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nu/nu428_s2_transferable_amounts_checked_line_6",
                "figure": "ca-nu/nu428_s2_line_10_input",
            },
            "blank": {"figure": "compute"},
            "produces": {"output": "ca-nu/nu428_s2_line_10_checked"},
        },
        {
            "name": "core/sum",
            "reference": "11",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nu/nu428_s2_line_8_checked",
                    "ca-nu/nu428_s2_line_9_checked",
                    "ca-nu/nu428_s2_line_10_checked",
                ]
            },
            "produces": {"output": "ca-nu/nu428_s2_deductions_line_11"},
        },
    ],
    "nu428_s2_line_12.yaml": [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "12",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_s2_spouse_income_line_7",
                "less": "ca-nu/nu428_s2_deductions_line_11",
            },
            "produces": {"output": "ca-nu/nu428_s2_adjusted_income_line_12"},
        }
    ],
    "nu428_s2_line_13.yaml": [
        {
            "name": "core/subtract_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_s2_transferable_amounts_checked_line_6",
                "less": "ca-nu/nu428_s2_adjusted_income_line_12",
            },
            "produces": {"output": "ca-nu/nu428_s2_unused_amounts"},
        },
        {
            "name": "core/first_record_count",
            "consumes": {"records": "ca/schedule_2.spouse_not_separated_90_days_checked"},
            "produces": {"output": "ca-nu/nu428_s2_not_separated_90_days"},
        },
        {
            "name": "core/times_count",
            "reference": "13",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_s2_unused_amounts",
                "count": "ca-nu/nu428_s2_not_separated_90_days",
            },
            "produces": {"output": "ca-nu/nu428_s2_amounts_transferred_line_13"},
        },
    ],
}
INPUTS = [
    ("ca-nu/nu428_s2_young_children_amount_line_1", "ca/cad", False, "0", True),
    ("ca-nu/nu428_s2_age_amount_line_2_input", "ca/cad", False, "0", True),
    ("ca-nu/nu428_s2_pension_income_amount_line_3_input", "ca/cad", False, "0", True),
    ("ca-nu/nu428_s2_disability_amount_line_4", "ca/cad", False, "0", True),
    ("ca-nu/nu428_s2_tuition_amount_line_5", "ca/cad", False, "0", True),
    ("ca-nu/nu428_s2_spouse_taxable_income_line_7_input", "ca/cad", False, None, True),
    ("ca-nu/nu428_s2_spouse_tax_line_7_input", "ca/cad", False, None, True),
    ("ca-nu/nu428_s2_line_8_input", "ca/cad", False, None, True),
    ("ca-nu/nu428_s2_line_9_input", "ca/cad", False, None, True),
    ("ca-nu/nu428_s2_line_10_input", "ca/cad", False, None, True),
]


def _load(name: str) -> dict[str, Any]:
    loaded = yaml.safe_load((PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


@pytest.mark.parametrize("name", list(STEPS))
def test_each_part_is_its_form_and_its_steps_in_line_order(name: str) -> None:
    part = _load(name)

    assert part["form"] == FORM
    assert [{k: v for k, v in s.items() if k != "title"} for s in part["capabilities"]] == STEPS[
        name
    ]


def test_the_inputs_are_the_partners_figures_in_whole_cents() -> None:
    part = _load("nu428_s2_inputs.yaml")

    assert part["form"] == FORM
    assert [
        (i["name"], i["unit"], i["required"], i["default"], i["whole_cents"])
        for i in part["inputs"]
    ] == INPUTS


def test_the_schedule_is_required_and_exports_line_13() -> None:
    form = _load("nu428_s2.yaml")["form"]

    assert form["name"] == "ca-nu/nu428_s2"
    assert form["required"] is True
    assert form["exports"] == ["ca-nu/nu428_s2_amounts_transferred_line_13"]
