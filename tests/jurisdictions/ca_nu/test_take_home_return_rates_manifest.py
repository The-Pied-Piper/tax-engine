"""The wiring of the Nunavut return summary's rates, read from the real `return.yaml`.

The marginal rate reads the six exports of the federal form `ca/take_home_marginal_rates`
and the northern residents form `ca/take_home_marginal_rates_northern_residents` (both imported
by the manifest) and adds Nunavut's own part; the values are in
`end_to_end/test_return_rates.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu

PART = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025" / "return.yaml"


def _steps() -> list[dict[str, Any]]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    steps = part["capabilities"]
    assert isinstance(steps, list)
    return steps


def test_the_return_still_totals_line_167_first() -> None:
    first = _steps()[0]

    assert first["name"] == "core/record_total"
    assert first["consumes"] == {"records": "ca/t1_tax_and_credits.refund_or_balance_owing"}
    assert first["produces"] == {"output": "ca/refund_or_balance_owing"}


def test_the_return_reads_the_federal_marginal_rate_form_instead_of_repeating_its_steps() -> None:
    # The federal facts (CPP, EI, the line 73 rate, the basic personal amount, the federal gate)
    # are in the `ca` package's form; the Nunavut return holds none of them.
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
        and step["consumes"]["records"].startswith("ca/take_home_marginal_rates.")
    ] == [
        "ca/take_home_marginal_rates.marginal_net_income_rate",
        "ca/take_home_marginal_rates.marginal_credit_contribution_rate",
        "ca/take_home_marginal_rates.marginal_federal_rate",
        "ca/take_home_marginal_rates.marginal_contribution_rate",
        "ca/take_home_marginal_rates.marginal_federal_bracket_column_rate",
        "ca/take_home_marginal_rates.marginal_federal_gate",
    ]
    assert [
        step["consumes"]["records"]
        for step in steps
        if step["name"] == "core/record_total"
        and "take_home_marginal_rates_northern_residents" in step["consumes"]["records"]
    ] == ["ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate"]


def test_every_step_after_line_167_has_no_title_and_no_reference() -> None:
    for step in _steps()[1:]:
        assert "title" not in step
        assert "reference" not in step


def test_the_northern_slope_is_taken_off_the_nunavut_bracket_rate_before_the_credits() -> None:
    steps = _steps()
    produced = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-nu/nunavut_bracket_rate_return"]["consumes"] == {
        "records": "ca-nu/nu428.nu428_bracket_rate_line_5"
    }
    assert by_output["ca-nu/marginal_nunavut_northern_deduction_slope"]["name"] == (
        "core/multiply_by_rate"
    )
    assert by_output["ca-nu/marginal_nunavut_northern_deduction_slope"]["consumes"] == {
        "base": "ca-nu/nunavut_bracket_rate_return",
        "rate": "ca-nu/marginal_northern_deduction_rate",
    }
    assert by_output["ca-nu/marginal_nunavut_bracket_rate_after_deduction"]["name"] == (
        "core/subtract_not_below_zero"
    )
    assert by_output["ca-nu/marginal_nunavut_bracket_rate_after_deduction"]["consumes"] == {
        "amount": "ca-nu/marginal_nunavut_bracket_rate",
        "less": "ca-nu/marginal_nunavut_northern_deduction_slope",
    }
    assert by_output["ca-nu/marginal_nunavut_rate_after_credits"]["consumes"] == {
        "amount": "ca-nu/marginal_nunavut_bracket_rate_after_deduction",
        "less": "ca-nu/marginal_nunavut_contribution_credit_rate",
    }
    assert produced.index("ca-nu/marginal_nunavut_northern_deduction_slope") < produced.index(
        "ca-nu/marginal_nunavut_bracket_rate_after_deduction"
    )
    assert produced.index("ca-nu/marginal_nunavut_bracket_rate_after_deduction") < produced.index(
        "ca-nu/marginal_nunavut_rate_after_credits"
    )


def test_the_nunavut_gate_reads_nu428_line_66() -> None:
    by_output = {step["produces"]["output"]: step for step in _steps()}

    assert by_output["ca-nu/nunavut_tax_after_credits_return"]["consumes"] == {
        "records": "ca-nu/nu428.nu428_nunavut_tax_line_66"
    }
    assert by_output["ca-nu/nunavut_rate_gate"]["params"] == {"table": "ca-nu/marginal_rate_gate"}
    assert by_output["ca-nu/nunavut_rate_gate"]["consumes"] == {
        "base": "ca-nu/nunavut_tax_after_credits_return"
    }


def test_the_federal_rate_has_the_northern_residents_slope_taken_off_with_the_federal_gate() -> (
    None
):
    steps = _steps()
    produced = [step["produces"]["output"] for step in steps]
    by_output = {step["produces"]["output"]: step for step in steps}

    assert by_output["ca-nu/marginal_federal_northern_deduction_column_slope"]["consumes"] == {
        "base": "ca-nu/marginal_federal_bracket_column_rate",
        "rate": "ca-nu/marginal_northern_deduction_rate",
    }
    assert by_output["ca-nu/marginal_federal_northern_deduction_slope"]["consumes"] == {
        "base": "ca-nu/marginal_federal_northern_deduction_column_slope",
        "rate": "ca-nu/marginal_federal_gate",
    }
    assert by_output["ca-nu/marginal_federal_rate_after_deduction"]["name"] == (
        "core/subtract_not_below_zero"
    )
    assert by_output["ca-nu/marginal_federal_rate_after_deduction"]["consumes"] == {
        "amount": "ca-nu/marginal_federal_rate",
        "less": "ca-nu/marginal_federal_northern_deduction_slope",
    }
    assert by_output["ca-nu/marginal_tax_rate"]["consumes"] == {
        "parts": [
            "ca-nu/marginal_federal_rate_after_deduction",
            "ca-nu/nunavut_marginal_rate",
            "ca-nu/marginal_contribution_rate",
        ]
    }
    assert produced.index("ca-nu/marginal_federal_rate_after_deduction") < produced.index(
        "ca-nu/marginal_tax_rate"
    )


def test_the_return_has_no_age_amount_steps() -> None:
    outputs = {step["produces"]["output"] for step in _steps()}

    assert not {output for output in outputs if "age" in output.split("/")[1].split("_")}
