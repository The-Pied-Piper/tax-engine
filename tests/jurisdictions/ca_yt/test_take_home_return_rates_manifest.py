"""The wiring of the Yukon return summary's rates, read from the real
`return.yaml`.

The marginal rate reads the four exports of the federal form `ca/take_home_marginal_rates`
(imported by the manifest) and adds Yukon's own part; the values are in
`end_to_end/test_return_marginal_tax_rate_values.py` and `..._gates.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_yt

PART = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025" / "return.yaml"


def _steps() -> list[dict[str, Any]]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    steps = part["capabilities"]
    assert isinstance(steps, list)
    return steps


def test_the_return_still_totals_line_167_first() -> None:
    first = _steps()[0]

    assert first["name"] == "core/record_total"
    assert first["consumes"] == {"records": "ca/t1_refund_or_balance_owing.refund_or_balance_owing"}
    assert first["produces"] == {"output": "ca/refund_or_balance_owing"}


def test_the_return_reads_the_federal_marginal_rate_form_instead_of_repeating_its_steps() -> None:
    # The federal facts (CPP, EI, the line 73 rate, the basic personal amount, the federal gate)
    # are in the `ca` package's form; the Yukon return holds none of them.
    steps = _steps()
    names = {step["produces"]["output"] for step in steps}

    assert (
        not {
            "ca/federal_bracket_rate_return",
            "ca/federal_tax_after_credits_return",
            "ca/federal_rate_gate",
            "ca/federal_marginal_rate",
        }
        & names
    )
    assert [
        step["consumes"]["records"]
        for step in steps
        if step["name"] == "core/record_total"
        and "take_home_marginal_rates" in step["consumes"]["records"]
    ] == [
        "ca/take_home_marginal_rates.marginal_net_income_rate",
        "ca/take_home_marginal_rates.marginal_credit_contribution_rate",
        "ca/take_home_marginal_rates.marginal_federal_rate",
        "ca/take_home_marginal_rates.marginal_federal_bracket_column_rate",
        "ca/take_home_marginal_rates.marginal_federal_gate",
        "ca/take_home_marginal_rates.marginal_contribution_rate",
        "ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate",
    ]


def test_every_step_after_line_167_has_no_title_and_no_reference() -> None:
    for step in _steps()[1:]:
        assert "title" not in step
        assert "reference" not in step


def test_the_bpa_age_spouse_and_dependant_terms_read_the_t1_amounts_and_enter_the_sum() -> None:
    steps = _steps()
    outputs = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-yt/marginal_net_income"]["consumes"] == {
        "records": "ca/t1_taxable_income.net_income_signed"
    }
    assert by_output["ca-yt/marginal_yukon_bpa_reduction_rate"]["params"] == {
        "taper": "ca/basic_personal_amount",
        "rounding": "ca/marginal_rate_rounding",
    }
    assert by_output["ca-yt/marginal_yukon_bpa_credit_rate"]["consumes"] == {
        "base": "ca-yt/marginal_yukon_phase_down_net_income_rate",
        "rate": "ca-yt/marginal_yukon_credit_rate",
    }
    assert by_output["ca-yt/marginal_age_income_over_threshold"]["consumes"] == {
        "records": "ca/t1_personal_amounts_copied_by_provinces.age_income_over_threshold"
    }
    assert by_output["ca-yt/marginal_age_amount_claimed"]["consumes"] == {
        "records": "ca/t1_personal_amounts_copied_by_provinces.age_amount_claimed"
    }
    assert by_output["ca-yt/marginal_age_rate"]["params"] == {"rate": "ca/age_rate"}
    assert by_output["ca-yt/marginal_yukon_age_credit_rate"]["consumes"] == {
        "base": "ca-yt/marginal_age_phase_down_net_income_rate",
        "rate": "ca-yt/marginal_yukon_credit_rate",
    }
    assert by_output["ca-yt/marginal_yukon_rate_before_gate"]["consumes"] == {
        "parts": [
            "ca-yt/marginal_yukon_rate_after_credits",
            "ca-yt/marginal_yukon_bpa_credit_rate",
            "ca-yt/marginal_yukon_age_credit_rate",
            "ca-yt/marginal_yukon_spouse_credit_rate",
            "ca-yt/marginal_yukon_eligible_dependant_credit_rate",
        ]
    }
    assert by_output["ca-yt/marginal_spouse_amount_claimed"]["consumes"] == {
        "records": "ca/schedule_5.spouse_amount_claimed"
    }
    assert by_output["ca-yt/marginal_yukon_spouse_credit_rate"]["consumes"] == {
        "base": "ca-yt/marginal_yukon_bpa_credit_rate",
        "rate": "ca-yt/marginal_spouse_amount_gate",
    }
    assert by_output["ca-yt/marginal_eligible_dependant_amount_claimed"]["consumes"] == {
        "records": "ca/schedule_5.eligible_dependant_amount_allowed"
    }
    assert by_output["ca-yt/marginal_yukon_eligible_dependant_credit_rate"]["consumes"] == {
        "base": "ca-yt/marginal_yukon_bpa_credit_rate",
        "rate": "ca-yt/marginal_eligible_dependant_amount_gate",
    }
    # The two terms come before the sum they are parts of, and the line 79 gate multiplies the sum.
    for term in ("ca-yt/marginal_yukon_bpa_credit_rate", "ca-yt/marginal_yukon_age_credit_rate"):
        assert outputs.index(term) < outputs.index("ca-yt/marginal_yukon_rate_before_gate")
    assert by_output["ca-yt/yukon_marginal_rate"]["consumes"] == {
        "base": "ca-yt/yukon_rate_gate",
        "rate": "ca-yt/marginal_yukon_rate_before_gate",
    }


def test_the_northern_residents_deduction_takes_its_slope_off_both_bracket_rates() -> None:
    steps = _steps()
    outputs = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-yt/marginal_northern_deduction_rate"]["consumes"] == {
        "records": "ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate"
    }
    assert by_output["ca-yt/marginal_yukon_northern_deduction_rate"]["consumes"] == {
        "base": "ca-yt/yukon_bracket_rate_return",
        "rate": "ca-yt/marginal_northern_deduction_rate",
    }
    assert by_output["ca-yt/marginal_yukon_bracket_rate_after_deduction"]["consumes"] == {
        "amount": "ca-yt/marginal_yukon_bracket_rate",
        "less": "ca-yt/marginal_yukon_northern_deduction_rate",
    }
    assert by_output["ca-yt/marginal_federal_northern_deduction_rate_before_gate"]["consumes"] == {
        "base": "ca-yt/marginal_federal_bracket_column_rate",
        "rate": "ca-yt/marginal_northern_deduction_rate",
    }
    assert by_output["ca-yt/marginal_federal_northern_deduction_rate"]["consumes"] == {
        "base": "ca-yt/marginal_federal_northern_deduction_rate_before_gate",
        "rate": "ca-yt/marginal_federal_gate",
    }
    assert by_output["ca-yt/marginal_federal_rate_after_deduction"]["consumes"] == {
        "amount": "ca-yt/marginal_federal_rate",
        "less": "ca-yt/marginal_federal_northern_deduction_rate",
    }
    assert by_output["ca-yt/marginal_tax_rate"]["consumes"] == {
        "parts": [
            "ca-yt/marginal_federal_rate_after_deduction",
            "ca-yt/yukon_marginal_rate",
            "ca-yt/marginal_contribution_rate",
        ]
    }
    assert outputs.index("ca-yt/marginal_federal_rate_after_deduction") < outputs.index(
        "ca-yt/marginal_tax_rate"
    )
