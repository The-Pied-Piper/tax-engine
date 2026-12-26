"""The step list of each Schedule PE(S2) part and of PE428 line 38, and the S2 inputs: each step
whole (capability, reference, unit, params, consumes, blank, produces) apart from its title (the
values are in `end_to_end/test_pe428_s2.py`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe

PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"

# Part file -> (form, steps in line order).
STEPS: dict[str, tuple[dict[str, str], list[dict[str, Any]]]] = {
    "pe428_s2_line_1.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "core/first_record_count",
                "consumes": {"records": "ca/t1_lines_copied_by_provinces.partner_age_65_or_older"},
                "blank": {"records": {"ca/partner_age_65_or_older": "pass_on"}},
                "produces": {"output": "ca-pe/pe428_s2_partner_age_65_or_older"},
            },
            {
                "name": "core/times_count",
                "reference": "1",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "amount": "ca-pe/pe428_s2_age_amount_line_1_input",
                    "count": "ca-pe/pe428_s2_partner_age_65_or_older",
                },
                "blank": {"count": "0"},
                "produces": {"output": "ca-pe/pe428_s2_age_amount_line_1"},
            },
        ],
    ),
    "pe428_s2_line_2.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "core/credit_amount",
                "unit": "ca/cad",
                "params": {"amount": "ca-pe/s2_pension_income_amount_maximum"},
                "produces": {"output": "ca-pe/pe428_s2_pension_income_amount_maximum_line_2"},
            },
            {
                "name": "core/at_most",
                "reference": "2",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-pe/pe428_s2_pension_income_amount_line_2",
                    "bound": "ca-pe/pe428_s2_pension_income_amount_maximum_line_2",
                },
                "produces": {"output": "ca-pe/pe428_s2_pension_income_amount_checked_line_2"},
            },
        ],
    ),
    "pe428_s2_line_5.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "core/sum",
                "reference": "5",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-pe/pe428_s2_age_amount_line_1",
                        "ca-pe/pe428_s2_pension_income_amount_checked_line_2",
                        "ca-pe/pe428_s2_disability_amount_line_3",
                        "ca-pe/pe428_s2_tuition_amount_line_4",
                    ]
                },
                "produces": {"output": "ca-pe/pe428_s2_transferable_amounts_line_5"},
            },
            {
                "name": "ca/amount_needing_a_figure",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-pe/pe428_s2_transferable_amounts_line_5",
                    "first": "ca-pe/pe428_s2_spouse_taxable_income_line_6_input",
                    "second": "ca-pe/pe428_s2_spouse_tax_line_6_input",
                },
                "blank": {"first": "compute", "second": "compute"},
                "produces": {"output": "ca-pe/pe428_s2_transferable_amounts_checked_line_5"},
            },
        ],
    ),
    "pe428_s2_line_6.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "ca/amount_or_divided_by_rate",
                "reference": "6",
                "unit": "ca/cad",
                "params": {"limit": "ca-pe/s2_spouse_income_limit"},
                "consumes": {
                    "amount": "ca-pe/pe428_s2_spouse_taxable_income_line_6_input",
                    "dividend": "ca-pe/pe428_s2_spouse_tax_line_6_input",
                },
                "blank": {"amount": "compute", "dividend": "compute"},
                "produces": {"output": "ca-pe/pe428_s2_spouse_income_line_6"},
            }
        ],
    ),
    "pe428_s2_line_10.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "ca/figure_needed_for_amount",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-pe/pe428_s2_transferable_amounts_checked_line_5",
                    "figure": "ca-pe/pe428_s2_line_7_input",
                },
                "blank": {"figure": "compute"},
                "produces": {"output": "ca-pe/pe428_s2_line_7_checked"},
            },
            {
                "name": "ca/figure_needed_for_amount",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-pe/pe428_s2_transferable_amounts_checked_line_5",
                    "figure": "ca-pe/pe428_s2_line_8_input",
                },
                "blank": {"figure": "compute"},
                "produces": {"output": "ca-pe/pe428_s2_line_8_checked"},
            },
            {
                "name": "ca/figure_needed_for_amount",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-pe/pe428_s2_transferable_amounts_checked_line_5",
                    "figure": "ca-pe/pe428_s2_line_9_input",
                },
                "blank": {"figure": "compute"},
                "produces": {"output": "ca-pe/pe428_s2_line_9_checked"},
            },
            {
                "name": "core/sum",
                "reference": "10",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-pe/pe428_s2_line_7_checked",
                        "ca-pe/pe428_s2_line_8_checked",
                        "ca-pe/pe428_s2_line_9_checked",
                    ]
                },
                "produces": {"output": "ca-pe/pe428_s2_deductions_line_10"},
            },
        ],
    ),
    "pe428_s2_line_11.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "11",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "amount": "ca-pe/pe428_s2_spouse_income_line_6",
                    "less": "ca-pe/pe428_s2_deductions_line_10",
                },
                "produces": {"output": "ca-pe/pe428_s2_adjusted_income_line_11"},
            }
        ],
    ),
    "pe428_s2_line_12.yaml": (
        {"name": "ca-pe/pe428_s2"},
        [
            {
                "name": "core/subtract_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "amount": "ca-pe/pe428_s2_transferable_amounts_checked_line_5",
                    "less": "ca-pe/pe428_s2_adjusted_income_line_11",
                },
                "produces": {"output": "ca-pe/pe428_s2_unused_amounts"},
            },
            {
                "name": "core/first_record_count",
                "consumes": {"records": "ca/schedule_2.spouse_not_separated_90_days_checked"},
                "produces": {"output": "ca-pe/pe428_s2_not_separated_90_days"},
            },
            {
                "name": "core/times_count",
                "reference": "12",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "amount": "ca-pe/pe428_s2_unused_amounts",
                    "count": "ca-pe/pe428_s2_not_separated_90_days",
                },
                "produces": {"output": "ca-pe/pe428_s2_amounts_transferred_line_12"},
            },
        ],
    ),
    "pe428_line_38.yaml": (
        {"name": "ca-pe/pe428"},
        [
            {
                "name": "core/record_total",
                "reference": "38",
                "unit": "ca/cad",
                "consumes": {"records": "ca-pe/pe428_s2.pe428_s2_amounts_transferred_line_12"},
                "produces": {
                    "output": "ca-pe/pe428_amounts_transferred_from_spouse_or_partner_line_38"
                },
            }
        ],
    ),
}

# Input name, unit, required, default, whole_cents.
INPUTS = [
    ("ca-pe/pe428_s2_age_amount_line_1_input", "ca/cad", False, "0", True),
    ("ca-pe/pe428_s2_pension_income_amount_line_2", "ca/cad", False, "0", True),
    ("ca-pe/pe428_s2_disability_amount_line_3", "ca/cad", False, "0", True),
    ("ca-pe/pe428_s2_tuition_amount_line_4", "ca/cad", False, "0", True),
    ("ca-pe/pe428_s2_spouse_taxable_income_line_6_input", "ca/cad", False, None, True),
    ("ca-pe/pe428_s2_spouse_tax_line_6_input", "ca/cad", False, None, True),
    ("ca-pe/pe428_s2_line_7_input", "ca/cad", False, None, True),
    ("ca-pe/pe428_s2_line_8_input", "ca/cad", False, None, True),
    ("ca-pe/pe428_s2_line_9_input", "ca/cad", False, None, True),
]


@pytest.mark.parametrize("part", STEPS)
def test_each_part_is_its_form_and_its_steps_in_line_order(part: str) -> None:
    form, steps = STEPS[part]
    loaded: dict[str, Any] = yaml.safe_load((PARTS / part).read_text(encoding="utf-8"))

    assert loaded["form"] == form
    assert [{k: v for k, v in s.items() if k != "title"} for s in loaded["capabilities"]] == steps


def test_the_inputs_are_optional_cent_figures_defaulting_as_the_form_needs() -> None:
    loaded: dict[str, Any] = yaml.safe_load(
        (PARTS / "pe428_s2_inputs.yaml").read_text(encoding="utf-8")
    )

    assert loaded["form"] == {"name": "ca-pe/pe428_s2"}
    assert [
        (i["name"], i["unit"], i["required"], i["default"], i.get("whole_cents"))
        for i in loaded["inputs"]
    ] == INPUTS


def test_the_schedule_is_required_and_exports_the_line_pe428_line_38_reads() -> None:
    form = yaml.safe_load((PARTS / "pe428_s2.yaml").read_text(encoding="utf-8"))

    assert form["form"]["exports"] == ["ca-pe/pe428_s2_amounts_transferred_line_12"]
    assert form["form"]["required"] is True
