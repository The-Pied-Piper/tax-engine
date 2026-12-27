"""Quebec's own Schedule 6 (5005-S6, 2025) as a form part set, `ca-qc/schedule_6`: its declaration
and the parts that differ from the shared federal `ca/schedule_6`.

Quebec prints the form with four columns, so lines 19, 21 and 24 are two `core/choose_by_count`
steps over the eligible dependant (one for a filer with no eligible spouse, one for a
filer with one) and a third over the eligible spouse (each figure read through its own dataset:
`core/rate_figure` for the rate, `core/credit_amount` for the amounts); line 17 chooses by the
eligible spouse alone, and line 20 multiplies by the chosen rate (`core/multiply_by_rate`, rounded
half-up to the cent). Line 26 prints one rate, so it stays the existing dataset. Line 14 (secondary
earner exemption) needs the spouse's income and is left out (owner ruling, 19 Nov 2026), so its
optional input is not declared. The figures that the lines produce are pinned in
`end_to_end/test_schedule_6.py`.
"""

from __future__ import annotations

from typing import Any

import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS

FORM = "ca-qc/schedule_6"
ELIGIBLE_DEPENDANT = "ca-qc/cwb_eligible_dependant"
SPOUSE = "ca-qc/cwb_eligible_spouse"
CONDITIONS = (
    "ca-qc/cwb_partner_separate_and_apart_90_days",
    "ca-qc/cwb_partner_not_resident_throughout_year",
    "ca-qc/cwb_partner_full_time_student_more_than_13_weeks",
    "ca-qc/cwb_partner_confined_90_days",
    "ca-qc/cwb_partner_exempt_from_income_tax",
    "ca-qc/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death",
    "ca-qc/cwb_partner_died_after_june_30_other_partner_on_december_31",
)
FILER_CONDITIONS = (
    "ca-qc/cwb_filer_not_resident_throughout_year",
    "ca-qc/cwb_filer_full_time_student_more_than_13_weeks",
    "ca-qc/cwb_filer_confined_90_days",
    "ca-qc/cwb_filer_exempt_from_income_tax",
    "ca-qc/cwb_filer_died_on_or_before_june_30",
)
SHAPE_KEYS = ("name", "reference", "params", "consumes", "produces")


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert part["form"]["name"] == FORM
    return part


def _steps(name: str) -> list[dict[str, Any]]:
    return [{key: step.get(key) for key in SHAPE_KEYS} for step in _part(name)["capabilities"]]


def test_the_form_declaration_exports_line_28() -> None:
    form = _part("schedule_6.yaml")["form"]

    assert form["required"] is True
    assert form["exports"] == ["ca-qc/cwb_benefit_line_28"]


def test_line_14_has_no_part_and_declares_no_input() -> None:
    assert (QUEBEC_PARTS / "schedule_6.yaml").is_file()
    assert not (QUEBEC_PARTS / "schedule_6_line_14_inputs.yaml").exists()
    declared = {
        entry["name"]
        for path in QUEBEC_PARTS.glob("schedule_6*.yaml")
        for entry in yaml.safe_load(path.read_text(encoding="utf-8")).get("inputs", [])
    }
    assert "ca-qc/cwb_secondary_earner_exemption" not in declared


def _figure(family: str) -> dict[str, Any]:
    return {
        "name": "core/credit_amount",
        "reference": None,
        "params": {"amount": f"ca-qc/{family}"},
        "consumes": None,
        "produces": {"output": f"ca-qc/{family}"},
    }


def _rate(family: str) -> dict[str, Any]:
    return {**_figure(family), "name": "core/rate_figure", "params": {"rate": f"ca-qc/{family}"}}


def _choice(
    count: str, when_none: str, when_any: str, output: str, reference: str | None = None
) -> dict[str, Any]:
    return {
        "name": "core/choose_by_count",
        "reference": reference,
        "params": None,
        "consumes": {"count": count, "when_none": when_none, "when_any": when_any},
        "produces": {"output": output},
    }


def test_line_38101_is_one_yes_or_no_check() -> None:
    assert _steps("schedule_6_line_38101.yaml") == [
        {
            "name": "ca/yes_or_no_count",
            "reference": None,
            "params": None,
            "consumes": {"count": "ca-qc/cwb_eligible_spouse_line_38101"},
            "produces": {"output": "ca-qc/cwb_eligible_spouse_checked_line_38101"},
        },
    ]


def test_the_partner_died_answer_is_one_yes_or_no_check() -> None:
    assert _steps("schedule_6_partner_died_on_or_before_june_30.yaml") == [
        {
            "name": "ca/yes_or_no_count",
            "reference": None,
            "params": None,
            "consumes": {"count": "ca-qc/cwb_partner_died_on_or_before_june_30"},
            "produces": {"output": "ca-qc/cwb_partner_died_on_or_before_june_30_checked"},
        },
    ]


def test_the_eligible_spouse_conditions_are_one_yes_or_no_check_each() -> None:
    assert _steps("schedule_6_eligible_spouse_conditions.yaml") == [
        {
            "name": "ca/yes_or_no_count",
            "reference": None,
            "params": None,
            "consumes": {"count": condition},
            "produces": {"output": f"{condition}_checked"},
        }
        for condition in CONDITIONS
    ]


DEPENDANT_CONDITIONS = (
    "ca-qc/cwb_dependant_custody_and_control_child",
    "ca-qc/cwb_dependant_kinship_child",
    "ca-qc/cwb_dependant_eligible_for_cwb",
    "ca-qc/cwb_dependant_died_after_june_30_not_living_with_you",
    "ca-qc/cwb_dependant_not_living_with_you_on_december_31",
    "ca-qc/cwb_dependant_died_on_or_before_june_30",
    "ca-qc/cwb_dependant_19_or_older_on_december_31",
    "ca-qc/cwb_dependant_partner_child",
    "ca-qc/cwb_resided_with_child",
)


def test_the_eligible_dependant_conditions_are_one_yes_or_no_check_each() -> None:
    steps = _steps("schedule_6_eligible_dependant_conditions.yaml") + _steps(
        "schedule_6_resided_with_child.yaml"
    )

    assert steps == [
        {
            "name": "ca/yes_or_no_count",
            "reference": None,
            "params": None,
            "consumes": {"count": condition},
            "produces": {"output": f"{condition}_checked"},
        }
        for condition in DEPENDANT_CONDITIONS
    ]


def test_the_filer_conditions_met_counts_the_checked_answers() -> None:
    assert _steps("schedule_6_filer_conditions_met.yaml") == [
        {
            "name": "ca/count_by_conditions",
            "reference": None,
            "params": {"conditions": "ca-qc/cwb_filer_conditions"},
            "consumes": {
                "counts": [
                    *(f"{condition}_checked" for condition in FILER_CONDITIONS),
                    "ca-qc/cwb_eligible_dependant",
                ],
                "amounts": [],
            },
            "produces": {"output": "ca-qc/cwb_filer_meets_conditions"},
        },
    ]


def test_line_28_is_line_22_less_line_27_times_the_filer_conditions_met() -> None:
    assert _steps("schedule_6_line_28.yaml") == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": None,
            "params": {"rounding": "ca-qc/exact_rounding"},
            "consumes": {
                "amount": "ca-qc/cwb_basic_benefit_line_22",
                "less": "ca-qc/cwb_reduction_line_27",
            },
            "produces": {"output": "ca-qc/cwb_benefit_before_filer_conditions"},
        },
        {
            "name": "core/times_count",
            "reference": "28",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/cwb_benefit_before_filer_conditions",
                "count": "ca-qc/cwb_filer_meets_conditions",
            },
            "produces": {"output": "ca-qc/cwb_benefit_line_28"},
        },
    ]


def test_the_eligible_spouse_needs_the_t1_spouse_answer_and_line_38101() -> None:
    assert _steps("schedule_6_eligible_spouse.yaml") == [
        {
            "name": "core/first_record_count",
            "reference": None,
            "params": None,
            "consumes": {
                "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-qc/cwb_spouse_or_common_law_partner"},
        },
        {
            "name": "ca/count_by_conditions",
            "reference": None,
            "params": {"conditions": "ca-qc/cwb_eligible_spouse_conditions"},
            "consumes": {
                "counts": [
                    "ca-qc/cwb_spouse_or_common_law_partner",
                    "ca-qc/cwb_eligible_spouse_checked_line_38101",
                    "ca-qc/cwb_partner_died_on_or_before_june_30_checked",
                    *(f"{condition}_checked" for condition in CONDITIONS),
                    "ca-qc/cwb_eligible_dependant",
                ],
                "amounts": [],
            },
            "produces": {"output": SPOUSE},
        },
    ]


def test_line_17_chooses_2400_or_3600_by_the_eligible_spouse() -> None:
    assert _steps("schedule_6_line_17.yaml") == [
        _figure("cwb_base_amount"),
        _figure("cwb_base_amount_with_eligible_spouse"),
        _choice(
            SPOUSE,
            "ca-qc/cwb_base_amount",
            "ca-qc/cwb_base_amount_with_eligible_spouse",
            "ca-qc/cwb_base_amount_line_17",
            "17",
        ),
    ]


def test_line_19_chooses_among_the_three_printed_rates() -> None:
    assert _steps("schedule_6_line_19.yaml") == [
        _rate("cwb_rate"),
        _rate("cwb_rate_with_eligible_dependant"),
        _rate("cwb_rate_with_eligible_spouse_and_dependant"),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_rate",
            "ca-qc/cwb_rate_with_eligible_dependant",
            "ca-qc/cwb_rate_without_eligible_spouse",
        ),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_rate",
            "ca-qc/cwb_rate_with_eligible_spouse_and_dependant",
            "ca-qc/cwb_rate_with_eligible_spouse",
        ),
        _choice(
            SPOUSE,
            "ca-qc/cwb_rate_without_eligible_spouse",
            "ca-qc/cwb_rate_with_eligible_spouse",
            "ca-qc/cwb_rate_line_19",
            "19",
        ),
    ]


def test_line_20_multiplies_line_18_by_line_19() -> None:
    assert _steps("schedule_6_line_20.yaml") == [
        {
            "name": "core/multiply_by_rate",
            "reference": "20",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "base": "ca-qc/cwb_working_income_over_base_amount",
                "rate": "ca-qc/cwb_rate_line_19",
            },
            "produces": {"output": "ca-qc/cwb_working_income_rate_line_20"},
        }
    ]


def test_line_24_chooses_among_the_four_printed_thresholds() -> None:
    assert _steps("schedule_6_line_24.yaml") == [
        _figure("cwb_reduction_threshold"),
        _figure("cwb_reduction_threshold_with_eligible_dependant"),
        _figure("cwb_reduction_threshold_with_eligible_spouse"),
        _figure("cwb_reduction_threshold_with_eligible_spouse_and_dependant"),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_reduction_threshold",
            "ca-qc/cwb_reduction_threshold_with_eligible_dependant",
            "ca-qc/cwb_reduction_threshold_without_eligible_spouse",
        ),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_reduction_threshold_with_eligible_spouse",
            "ca-qc/cwb_reduction_threshold_with_eligible_spouse_and_dependant",
            "ca-qc/cwb_reduction_threshold_for_eligible_spouse",
        ),
        _choice(
            SPOUSE,
            "ca-qc/cwb_reduction_threshold_without_eligible_spouse",
            "ca-qc/cwb_reduction_threshold_for_eligible_spouse",
            "ca-qc/cwb_reduction_threshold_line_24",
            "24",
        ),
    ]


def test_line_21_chooses_the_printed_maximum_then_applies_the_age_19_test() -> None:
    assert _steps("schedule_6_line_21.yaml") == [
        _figure("cwb_maximum"),
        _figure("cwb_maximum_with_eligible_dependant"),
        _figure("cwb_maximum_with_eligible_spouse"),
        _figure("cwb_maximum_with_eligible_spouse_and_dependant"),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_maximum",
            "ca-qc/cwb_maximum_with_eligible_dependant",
            "ca-qc/cwb_maximum_claim",
        ),
        _choice(
            ELIGIBLE_DEPENDANT,
            "ca-qc/cwb_maximum_with_eligible_spouse",
            "ca-qc/cwb_maximum_with_eligible_spouse_and_dependant",
            "ca-qc/cwb_maximum_claim_with_eligible_spouse",
        ),
        _choice(
            SPOUSE,
            "ca-qc/cwb_maximum_claim",
            "ca-qc/cwb_maximum_claim_with_eligible_spouse",
            "ca-qc/cwb_maximum_chosen",
        ),
        {
            "name": "core/times_count",
            "reference": "21",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/cwb_maximum_chosen",
                "count": "ca-qc/cwb_age_19_or_older",
            },
            "produces": {"output": "ca-qc/cwb_maximum_line_21"},
        },
    ]
