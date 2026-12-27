"""The step list of each Schedule NB(S11) part and of NB428 line 35, and the S11 inputs: each step
whole (capability, reference, unit, params, consumes, blank, produces) apart from its title (the
values are in `end_to_end/test_nb_s11.py`).

Form text (Schedule NB(S11), CRA 5004-s11-25e.txt): "Line 3: Line 1 plus line 2"; "Line 4: Amount
from line 8 of your Form NB428 divided by 9.4%"; "Line 5: Enter the amount from line 33 of your
Form NB428."; "Line 6: Line 4 minus line 5 (if negative, enter "0")"; "Line 7: Enter whichever is
less: amount from line 1 or line 6."; "Line 8: Line 6 minus line 7"; "Line 9: Enter whichever is
less: amount from line 2 or line 8."; "Line 10: Line 7 plus line 9 Enter this amount on line 58560
of your Form NB428."; back: "Line 13: Line 11 minus line 12"; "Line 14: Amount from line 2 of the
previous page (maximum $5,000)"; "Line 16: Line 14 minus line 15 (if negative, enter "0")"; "Line 17
and line 59200: ... (cannot be more than the amount at line 16)"; "Line 18: Line 13 minus line 17".
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nb

PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
S11 = {"name": "ca-nb/nb_s11"}
CENT = {"rounding": "ca-nb/cent_rounding"}

# Part file -> (form, steps in line order).
STEPS: dict[str, tuple[dict[str, str], list[dict[str, Any]]]] = {
    "nb_s11_line_3.yaml": (
        S11,
        [
            {
                "name": "core/sum",
                "reference": "3",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "parts": [
                        "ca-nb/nb_s11_unused_amounts_line_1",
                        "ca-nb/nb_s11_federal_tuition_line_2",
                    ]
                },
                "produces": {"output": "ca-nb/nb_s11_total_available_line_3"},
            }
        ],
    ),
    "nb_s11_line_4.yaml": (
        S11,
        [
            {
                "name": "core/record_total",
                "unit": "ca/cad",
                "consumes": {"records": "ca/t1_deductions_from_net_income.taxable_income"},
                "produces": {"output": "ca-nb/nb_s11_taxable_income"},
            },
            {
                "name": "core/record_total",
                "unit": "ca/cad",
                "consumes": {"records": "ca-nb/nb428.nb428_tax_on_taxable_income_line_8"},
                "produces": {"output": "ca-nb/nb_s11_new_brunswick_tax_on_taxable_income"},
            },
            {
                "name": "ca/amount_or_divided_by_rate",
                "reference": "4",
                "unit": "ca/cad",
                "params": {"limit": "ca-nb/unused_tuition_income_limit"},
                "consumes": {
                    "amount": "ca-nb/nb_s11_taxable_income",
                    "dividend": "ca-nb/nb_s11_new_brunswick_tax_on_taxable_income",
                },
                "produces": {"output": "ca-nb/nb_s11_income_base_line_4"},
            },
        ],
    ),
    "nb_s11_line_5.yaml": (
        S11,
        [
            {
                "name": "core/record_total",
                "reference": "5",
                "unit": "ca/cad",
                "consumes": {"records": "ca-nb/nb428.nb428_credits_subtotal_line_33"},
                "produces": {"output": "ca-nb/nb_s11_credits_line_5"},
            }
        ],
    ),
    "nb_s11_line_6.yaml": (
        S11,
        [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "6",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "amount": "ca-nb/nb_s11_income_base_line_4",
                    "less": "ca-nb/nb_s11_credits_line_5",
                },
                "produces": {"output": "ca-nb/nb_s11_income_base_less_credits_line_6"},
            }
        ],
    ),
    "nb_s11_line_7.yaml": (
        S11,
        [
            {
                "name": "core/lesser_of",
                "reference": "7",
                "unit": "ca/cad",
                "consumes": {
                    "amounts": [
                        "ca-nb/nb_s11_unused_amounts_line_1",
                        "ca-nb/nb_s11_income_base_less_credits_line_6",
                    ]
                },
                "produces": {"output": "ca-nb/nb_s11_unused_amounts_claimed_line_7"},
            }
        ],
    ),
    "nb_s11_line_8.yaml": (
        S11,
        [
            {
                "name": "core/subtract",
                "reference": "8",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "amount": "ca-nb/nb_s11_income_base_less_credits_line_6",
                    "less": "ca-nb/nb_s11_unused_amounts_claimed_line_7",
                },
                "produces": {"output": "ca-nb/nb_s11_remainder_line_8"},
            }
        ],
    ),
    "nb_s11_line_9.yaml": (
        S11,
        [
            {
                "name": "core/lesser_of",
                "reference": "9",
                "unit": "ca/cad",
                "consumes": {
                    "amounts": [
                        "ca-nb/nb_s11_federal_tuition_line_2",
                        "ca-nb/nb_s11_remainder_line_8",
                    ]
                },
                "produces": {"output": "ca-nb/nb_s11_tuition_amount_line_9"},
            }
        ],
    ),
    "nb_s11_line_10.yaml": (
        S11,
        [
            {
                "name": "core/sum",
                "reference": "10",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "parts": [
                        "ca-nb/nb_s11_unused_amounts_claimed_line_7",
                        "ca-nb/nb_s11_tuition_amount_line_9",
                    ]
                },
                "produces": {"output": "ca-nb/nb_s11_amount_claimed_line_10"},
            }
        ],
    ),
    "nb_s11_line_13.yaml": (
        S11,
        [
            {
                "name": "core/subtract",
                "reference": "13",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "amount": "ca-nb/nb_s11_total_available_line_3",
                    "less": "ca-nb/nb_s11_amount_claimed_line_10",
                },
                "produces": {"output": "ca-nb/nb_s11_total_unused_line_13"},
            }
        ],
    ),
    "nb_s11_line_14.yaml": (
        S11,
        [
            {
                "name": "core/capped_amount",
                "reference": "14",
                "unit": "ca/cad",
                "params": {"cap": "ca-nb/unused_tuition_transfer_maximum"},
                "consumes": {"base": "ca-nb/nb_s11_federal_tuition_line_2"},
                "produces": {"output": "ca-nb/nb_s11_transferable_maximum_line_14"},
            }
        ],
    ),
    "nb_s11_line_16.yaml": (
        S11,
        [
            {
                "name": "core/subtract_not_below_zero",
                "reference": "16",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "amount": "ca-nb/nb_s11_transferable_maximum_line_14",
                    "less": "ca-nb/nb_s11_tuition_amount_line_9",
                },
                "produces": {"output": "ca-nb/nb_s11_available_to_transfer_line_16"},
            }
        ],
    ),
    "nb_s11_line_17.yaml": (
        S11,
        [
            {
                "name": "ca/yes_or_no_count",
                "consumes": {"count": "ca-nb/nb_s11_transfer_to_parent_or_grandparent_line_17"},
                "blank": {"count": "0"},
                "produces": {"output": "ca-nb/nb_s11_transfer_to_parent_or_grandparent_checked"},
            },
            {
                "name": "ca/yes_or_no_count",
                "consumes": {"count": "ca-nb/nb_s11_spouse_claims_you_line_17"},
                "blank": {"count": "0"},
                "produces": {"output": "ca-nb/nb_s11_spouse_claims_you_checked"},
            },
            {
                "name": "ca/count_by_conditions",
                "params": {"conditions": "ca-nb/unused_tuition_transfer_conditions"},
                "consumes": {
                    "counts": [
                        "ca-nb/nb_s11_transfer_to_parent_or_grandparent_checked",
                        "ca-nb/nb_s11_spouse_claims_you_checked",
                    ],
                    "amounts": [],
                },
                "produces": {"output": "ca-nb/nb_s11_transfer_allowed"},
            },
            {
                "name": "core/times_count",
                "unit": "ca/cad",
                "params": {"rounding": "ca-nb/exact_rounding"},
                "consumes": {
                    "amount": "ca-nb/nb_s11_available_to_transfer_line_16",
                    "count": "ca-nb/nb_s11_transfer_allowed",
                },
                "produces": {"output": "ca-nb/nb_s11_transferable_after_note"},
            },
            {
                "name": "core/at_most",
                "reference": "17",
                "unit": "ca/cad",
                "consumes": {
                    "amount": "ca-nb/nb_s11_amount_transferred_line_17",
                    "bound": "ca-nb/nb_s11_transferable_after_note",
                },
                "produces": {"output": "ca-nb/nb_s11_amount_transferred_checked_line_17"},
            },
        ],
    ),
    "nb_s11_line_18.yaml": (
        S11,
        [
            {
                "name": "core/subtract",
                "reference": "18",
                "unit": "ca/cad",
                "params": CENT,
                "consumes": {
                    "amount": "ca-nb/nb_s11_total_unused_line_13",
                    "less": "ca-nb/nb_s11_amount_transferred_checked_line_17",
                },
                "produces": {"output": "ca-nb/nb_s11_carry_forward_line_18"},
            }
        ],
    ),
    "nb428_line_35.yaml": (
        {"name": "ca-nb/nb428_tax"},
        [
            {
                "name": "core/record_total",
                "reference": "35",
                "unit": "ca/cad",
                "consumes": {"records": "ca-nb/nb_s11.nb_s11_amount_claimed_line_10"},
                "produces": {"output": "ca-nb/nb428_tuition_and_education_amounts_line_35"},
            }
        ],
    ),
}

# Part file -> (input name, printed basis).
INPUTS = {
    "nb_s11_line_1_inputs.yaml": (
        "ca-nb/nb_s11_unused_amounts_line_1",
        "Line 1: Enter your unused amounts from your 2024 notice of assessment or reassessment.",
    ),
    "nb_s11_line_2_inputs.yaml": (
        "ca-nb/nb_s11_federal_tuition_line_2",
        "Line 2 and line 59140: Enter the amount from line 8 of your federal Schedule 11.",
    ),
    "nb_s11_line_17_input.yaml": (
        "ca-nb/nb_s11_amount_transferred_line_17",
        "Line 17 and line 59200: Enter the provincial amount you are transferring to a designated "
        "individual as shown on your Tuition and Enrolment Certificate (cannot be more than the "
        "amount at line 16).",
    ),
}


@pytest.mark.parametrize("part", STEPS)
def test_each_part_is_its_form_and_its_steps_in_line_order(part: str) -> None:
    form, steps = STEPS[part]
    loaded: dict[str, Any] = yaml.safe_load((PARTS / part).read_text(encoding="utf-8"))

    assert loaded["form"] == form
    assert [{k: v for k, v in s.items() if k != "title"} for s in loaded["capabilities"]] == steps


@pytest.mark.parametrize("part", INPUTS)
def test_each_input_is_an_optional_cent_figure_read_as_zero_when_left_out(part: str) -> None:
    name, basis = INPUTS[part]
    loaded: dict[str, Any] = yaml.safe_load((PARTS / part).read_text(encoding="utf-8"))

    assert loaded["form"] == S11
    declaration = loaded["inputs"][0]
    assert declaration["name"] == name
    assert declaration["unit"] == "ca/cad"
    assert declaration["required"] is False
    assert declaration["whole_cents"] is True
    assert declaration["default"] == "0"
    assert declaration["basis"] == basis


def test_the_two_line_17_answers_are_optional_counts_left_blank_when_left_out() -> None:
    loaded: dict[str, Any] = yaml.safe_load(
        (PARTS / "nb_s11_line_17_input.yaml").read_text(encoding="utf-8")
    )

    answers = loaded["inputs"][1:]
    assert [a["name"] for a in answers] == [
        "ca-nb/nb_s11_transfer_to_parent_or_grandparent_line_17",
        "ca-nb/nb_s11_spouse_claims_you_line_17",
    ]
    for answer in answers:
        assert answer["required"] is False
        assert answer["default"] is None
        assert "unit" not in answer
        assert "line 58120 or line 58640 of their Form NB428" in answer["basis"]


def test_the_schedule_is_required_and_exports_lines_3_10_13_16_17_and_18() -> None:
    form = yaml.safe_load((PARTS / "nb_s11.yaml").read_text(encoding="utf-8"))

    assert form["form"]["exports"] == [
        "ca-nb/nb_s11_total_available_line_3",
        "ca-nb/nb_s11_amount_claimed_line_10",
        "ca-nb/nb_s11_total_unused_line_13",
        "ca-nb/nb_s11_available_to_transfer_line_16",
        "ca-nb/nb_s11_amount_transferred_checked_line_17",
        "ca-nb/nb_s11_carry_forward_line_18",
    ]
    assert form["form"]["required"] is True
