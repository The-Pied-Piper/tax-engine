"""The step list of each Schedule 2 part and of T1 line 105, and the Schedule 2 inputs: each step
whole (capability, reference, unit, params, consumes, blank, produces) apart from its title (the
values are in `ca_on/end_to_end/test_return_federal_schedule_2.py`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca

FORMS = Path(tax_engine.jurisdictions.ca.__file__).parent / "forms"
SCHEDULE_2 = FORMS / "schedule_2"
T1 = FORMS / "t1_tax_and_credits"
SCHEDULE_2_FORM = {"name": "ca/schedule_2"}
T1_FORM = {"name": "ca/t1_tax_and_credits"}

# Part file -> (form, steps in line order).
STEPS: dict[Path, tuple[dict[str, str], list[dict[str, Any]]]] = {
    SCHEDULE_2 / "schedule_2_line_1.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/first_record_count",
                "consumes": {"records": "ca/t1_lines_copied_by_provinces.partner_age_65_or_older"},
                "blank": {"records": {"ca/partner_age_65_or_older": "pass_on"}},
                "produces": {"output": "ca/schedule_2_partner_age_65_or_older"},
            },
            {
                "name": "core/times_count",
                "reference": "1",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "amount": "ca/spouse_return_age_amount",
                    "count": "ca/schedule_2_partner_age_65_or_older",
                },
                "blank": {"count": "0"},
                "produces": {"output": "ca/schedule_2_age_amount_line_1"},
            },
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_3.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/credit_amount",
                "unit": "ca/cad",
                "params": {"amount": "ca/spouse_return_pension_income_amount_maximum"},
                "produces": {"output": "ca/spouse_return_pension_income_amount_maximum"},
            },
            {
                "name": "core/at_most",
                "reference": "3",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca/spouse_return_pension_income_amount",
                    "bound": "ca/spouse_return_pension_income_amount_maximum",
                },
                "produces": {"output": "ca/spouse_return_pension_income_amount_checked"},
            },
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_5.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/credit_amount",
                "unit": "ca/cad",
                "params": {"amount": "ca/spouse_designated_tuition_maximum"},
                "produces": {"output": "ca/spouse_designated_tuition_maximum"},
            },
            {
                "name": "core/at_most",
                "reference": "5",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca/spouse_designated_tuition",
                    "bound": "ca/spouse_designated_tuition_maximum",
                },
                "produces": {"output": "ca/spouse_designated_tuition_checked"},
            },
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_6.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/sum",
                "reference": "6",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca/schedule_2_age_amount_line_1",
                        "ca/spouse_return_infirm_children_amount",
                        "ca/spouse_return_pension_income_amount_checked",
                        "ca/spouse_return_disability_amount",
                        "ca/spouse_designated_tuition_checked",
                    ]
                },
                "produces": {"output": "ca/spouse_transferable_amounts"},
            },
            {
                "name": "ca/amount_needing_a_figure",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca/spouse_transferable_amounts",
                    "first": "ca/spouse_return_taxable_income",
                    "second": "ca/spouse_return_federal_basic_tax",
                },
                "blank": {"first": "compute", "second": "compute"},
                "produces": {"output": "ca/schedule_2_transferable_amounts_checked_line_6"},
            },
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_7.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "ca/amount_or_divided_by_rate",
                "reference": "7",
                "unit": "ca/cad",
                "params": {"limit": "ca/s2_spouse_income_limit"},
                "consumes": {
                    "amount": "ca/spouse_return_taxable_income",
                    "dividend": "ca/spouse_return_federal_basic_tax",
                },
                "blank": {"amount": "compute", "dividend": "compute"},
                "produces": {"output": "ca/spouse_income_for_transfer"},
            }
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_11.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "ca/figure_needed_for_amount",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca/schedule_2_transferable_amounts_checked_line_6",
                    "figure": figure,
                },
                "blank": {"figure": "compute"},
                "produces": {"output": f"ca/schedule_2_line_{line}_checked"},
            }
            for line, figure in (
                ("8", "ca/spouse_return_basic_personal_amount"),
                ("9", "ca/spouse_return_line_96"),
                ("10", "ca/spouse_return_federal_tuition_amount"),
            )
        ]
        + [
            {
                "name": "core/sum",
                "reference": "11",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca/schedule_2_line_8_checked",
                        "ca/schedule_2_line_9_checked",
                        "ca/schedule_2_line_10_checked",
                    ]
                },
                "produces": {"output": "ca/spouse_credits_used"},
            }
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_12.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "12",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "amount": "ca/spouse_income_for_transfer",
                    "less": "ca/spouse_credits_used",
                },
                "produces": {"output": "ca/spouse_adjusted_taxable_income"},
            }
        ],
    ),
    SCHEDULE_2 / "schedule_2_line_13.yaml": (
        SCHEDULE_2_FORM,
        [
            {
                "name": "core/subtract_not_below_zero",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "amount": "ca/schedule_2_transferable_amounts_checked_line_6",
                    "less": "ca/spouse_adjusted_taxable_income",
                },
                "produces": {"output": "ca/spouse_unused_amounts"},
            },
            {
                "name": "ca/yes_or_no_count",
                "consumes": {"count": "ca/spouse_not_separated_90_days"},
                "blank": {"count": "1"},
                "produces": {"output": "ca/spouse_not_separated_90_days_checked"},
            },
            {
                "name": "core/times_count",
                "reference": "13",
                "unit": "ca/cad",
                "params": {"rounding": "ca/cent_rounding"},
                "consumes": {
                    "amount": "ca/spouse_unused_amounts",
                    "count": "ca/spouse_not_separated_90_days_checked",
                },
                "produces": {"output": "ca/schedule_2_amounts_transferred_line_13"},
            },
        ],
    ),
    T1 / "t1_tax_and_credits_line_105.yaml": (
        T1_FORM,
        [
            {
                "name": "core/record_total",
                "reference": "32600",
                "unit": "ca/cad",
                "consumes": {"records": "ca/schedule_2.schedule_2_amounts_transferred_line_13"},
                "produces": {"output": "ca/amounts_transferred_from_spouse"},
            }
        ],
    ),
}

# Input name, unit, required, default, whole_cents.
INPUTS = [
    ("ca/spouse_return_age_amount", "ca/cad", False, "0", True),
    ("ca/spouse_return_infirm_children_amount", "ca/cad", False, "0", True),
    ("ca/spouse_return_pension_income_amount", "ca/cad", False, "0", True),
    ("ca/spouse_return_disability_amount", "ca/cad", False, "0", True),
    ("ca/spouse_designated_tuition", "ca/cad", False, "0", True),
    ("ca/spouse_return_taxable_income", "ca/cad", False, None, True),
    ("ca/spouse_return_federal_basic_tax", "ca/cad", False, None, True),
    ("ca/spouse_return_basic_personal_amount", "ca/cad", False, None, True),
    ("ca/spouse_return_line_96", "ca/cad", False, None, True),
    ("ca/spouse_return_federal_tuition_amount", "ca/cad", False, None, True),
    ("ca/spouse_not_separated_90_days", None, False, None, None),
]


@pytest.mark.parametrize("part", STEPS, ids=lambda part: part.name)
def test_each_part_is_its_form_and_its_steps_in_line_order(part: Path) -> None:
    form, steps = STEPS[part]
    loaded: dict[str, Any] = yaml.safe_load(part.read_text(encoding="utf-8"))

    assert loaded["form"] == form
    assert [{k: v for k, v in s.items() if k != "title"} for s in loaded["capabilities"]] == steps


def test_the_inputs_are_optional_cent_figures_defaulting_as_the_form_needs() -> None:
    loaded: dict[str, Any] = yaml.safe_load(
        (SCHEDULE_2 / "schedule_2_inputs.yaml").read_text(encoding="utf-8")
    )

    assert loaded["form"] == SCHEDULE_2_FORM
    assert [
        (i["name"], i.get("unit"), i["required"], i["default"], i.get("whole_cents"))
        for i in loaded["inputs"]
    ] == INPUTS


def test_the_schedule_is_required_and_exports_line_13_and_the_separation_answer() -> None:
    form = yaml.safe_load((SCHEDULE_2 / "schedule_2.yaml").read_text(encoding="utf-8"))

    assert form["form"]["exports"] == [
        "ca/schedule_2_amounts_transferred_line_13",
        "ca/spouse_not_separated_90_days_checked",
    ]
    assert form["form"]["required"] is True


def test_t1_line_106_adds_line_105_after_the_student_loan_interest() -> None:
    loaded = yaml.safe_load((T1 / "t1_tax_and_credits_line_106.yaml").read_text(encoding="utf-8"))
    total = next(s for s in loaded["capabilities"] if s["reference"] == "106")

    assert total["consumes"]["parts"] == [
        "ca/credit_amounts_subtotal",
        "ca/student_loan_interest_line_102",
        "ca/amounts_transferred_from_spouse",
    ]
