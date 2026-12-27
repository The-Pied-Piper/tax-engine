"""The wiring of the Northwest Territories return summary's rates, read from the real
`return.yaml`.

The marginal rate reads the four exports of the federal form `ca/take_home_marginal_rates`
(imported by the manifest) and adds Northwest Territories's own part; the values are in
`end_to_end/test_return_marginal_tax_rate_values.py` and `..._gates.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nt

PART = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025" / "return.yaml"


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
    # are in the `ca` package's form; the Northwest Territories return holds none of them.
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


def test_the_age_amount_term_reads_the_two_nt428_exports_and_enters_the_rate_after_credits() -> (
    None
):
    steps = _steps()
    outputs = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-nt/marginal_age_income_over_threshold"]["consumes"] == {
        "records": "ca-nt/nt428_credits.worksheet_nt428_age_amount_line_4"
    }
    assert by_output["ca-nt/marginal_age_amount_claimed"]["consumes"] == {
        "records": "ca-nt/nt428_credits.nt428_age_amount_claimed_line_10"
    }
    assert by_output["ca-nt/marginal_age_rate"]["params"] == {"rate": "ca-nt/age_rate"}
    assert by_output["ca-nt/marginal_northwest_territories_age_credit_rate"]["consumes"] == {
        "base": "ca-nt/marginal_age_phase_down_net_income_rate",
        "rate": "ca-nt/marginal_northwest_territories_credit_rate",
    }
    assert by_output["ca-nt/marginal_northwest_territories_rate_before_gate"]["consumes"] == {
        "parts": [
            "ca-nt/marginal_northwest_territories_rate_after_credits",
            "ca-nt/marginal_northwest_territories_age_credit_rate",
        ]
    }
    # The age term comes before the sum it is a part of, and the line 66 gate multiplies the sum.
    assert outputs.index("ca-nt/marginal_northwest_territories_age_credit_rate") < outputs.index(
        "ca-nt/marginal_northwest_territories_rate_before_gate"
    )
    assert by_output["ca-nt/northwest_territories_marginal_rate"]["consumes"] == {
        "base": "ca-nt/northwest_territories_rate_gate",
        "rate": "ca-nt/marginal_northwest_territories_rate_before_gate",
    }


def test_the_northern_residents_deduction_takes_its_slope_off_both_bracket_rates() -> None:
    steps = _steps()
    outputs = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-nt/marginal_northern_deduction_rate"]["consumes"] == {
        "records": "ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate"
    }
    assert by_output["ca-nt/marginal_northwest_territories_northern_deduction_rate"][
        "consumes"
    ] == {
        "base": "ca-nt/northwest_territories_bracket_rate_return",
        "rate": "ca-nt/marginal_northern_deduction_rate",
    }
    assert by_output["ca-nt/marginal_northwest_territories_bracket_rate_after_deduction"][
        "consumes"
    ] == {
        "amount": "ca-nt/marginal_northwest_territories_bracket_rate",
        "less": "ca-nt/marginal_northwest_territories_northern_deduction_rate",
    }
    assert by_output["ca-nt/marginal_federal_northern_deduction_rate_before_gate"]["consumes"] == {
        "base": "ca-nt/marginal_federal_bracket_column_rate",
        "rate": "ca-nt/marginal_northern_deduction_rate",
    }
    assert by_output["ca-nt/marginal_federal_northern_deduction_rate"]["consumes"] == {
        "base": "ca-nt/marginal_federal_northern_deduction_rate_before_gate",
        "rate": "ca-nt/marginal_federal_gate",
    }
    assert by_output["ca-nt/marginal_federal_rate_after_deduction"]["consumes"] == {
        "amount": "ca-nt/marginal_federal_rate",
        "less": "ca-nt/marginal_federal_northern_deduction_rate",
    }
    assert by_output["ca-nt/marginal_tax_rate"]["consumes"] == {
        "parts": [
            "ca-nt/marginal_federal_rate_after_deduction",
            "ca-nt/northwest_territories_marginal_rate",
            "ca-nt/marginal_contribution_rate",
        ]
    }
    assert outputs.index("ca-nt/marginal_federal_rate_after_deduction") < outputs.index(
        "ca-nt/marginal_tax_rate"
    )
