"""The Ontario take-home manifest asks the caller for the gross salary and for nothing else.

The take-home calculator has one input. Every other input a form declares must be optional, with
its blank rule (a fixed fallback or `compute`), or a salary-only request is refused.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import tax_engine.jurisdictions.ca_on
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.manifest import Manifest
from tax_engine.registrations import JURISDICTIONS, artifact_kinds, units
from tests.manifest_support import inputs_of

SALARY = "ca/employment_income"


def _manifest() -> Manifest:
    source = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    (manifest,) = source.get_jurisdiction(JurisdictionCode("CA-ON")).manifests
    return manifest


def test_the_salary_is_the_only_required_input() -> None:
    required = {
        name for name, declaration in inputs_of(_manifest()).items() if declaration.required
    }

    assert required == {SALARY}


def test_the_return_exports_line_167_and_the_marginal_rate() -> None:
    # The federal marginal rate, the Ontario marginal rate and the health premium slope are read
    # inside the return by the final sum, so they are no longer exported (nor are the gates).
    (default,) = (form for form in _manifest().forms if form.name == "ca-on/return")

    assert set(default.exports) == {
        "ca-on/average_tax_rate",
        "ca-on/marginal_tax_rate",
        "ca/refund_or_balance_owing",
    }


EXACT = {"rounding": "ca-on/exact_rounding"}


def _band(
    table: str, base: str, output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/amount_by_band_rate", {"table": table}, {"base": base}, {"output": output})


def _record_total(
    records: str, output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/record_total", {}, {"records": records}, {"output": output})


def _rate_figure(
    rate: str, output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/rate_figure", {"rate": rate}, {}, {"output": output})


def _multiply(
    base: str, rate: str, output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/multiply_by_rate", EXACT, {"base": base, "rate": rate}, {"output": output})


def _subtract(
    amount: str, less: str, output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/subtract", EXACT, {"amount": amount, "less": less}, {"output": output})


def _sum(
    parts: tuple[str, ...], output: str
) -> tuple[str, dict[str, str], dict[str, Any], dict[str, str]]:
    return ("core/sum", EXACT, {"parts": parts}, {"output": output})


def test_the_return_exports_no_rate_part_but_line_167_and_the_marginal_rate() -> None:
    (default,) = (form for form in _manifest().forms if form.name == "ca-on/return")

    assert set(default.exports) == {
        "ca-on/average_tax_rate",
        "ca-on/marginal_tax_rate",
        "ca/refund_or_balance_owing",
    }


def test_the_t1_exports_line_42900_basic_federal_tax_for_the_return() -> None:
    (t1,) = (form for form in _manifest().forms if form.name == "ca/t1_tax_and_credits")

    assert "ca/federal_tax_after_credits" in t1.exports


def test_the_return_reads_the_federal_marginal_rate_form_instead_of_repeating_its_steps() -> None:
    # The federal facts (CPP, EI, the line 73 rate, the basic personal amount, the federal gate)
    # are in the `ca` package's form; the Ontario return holds none of them.
    steps = _return_steps()
    names = {name for *_, produces in steps for name in produces.values()}

    assert (
        not {
            "ca/federal_bracket_rate_return",
            "ca/federal_tax_after_credits_return",
            "ca/federal_rate_gate",
            "ca-on/marginal_cpp_base_rate",
            "ca-on/marginal_ei_rate",
            "ca-on/federal_bpa_phase_down_gate",
        }
        & names
    )
    assert [
        consumes["records"]
        for name, _, consumes, _ in steps
        if name == "core/record_total" and "take_home_marginal_rates" in consumes["records"]
    ] == [
        "ca/take_home_marginal_rates.marginal_net_income_rate",
        "ca/take_home_marginal_rates.marginal_credit_contribution_rate",
        "ca/take_home_marginal_rates.marginal_federal_rate",
        "ca/take_home_marginal_rates.marginal_contribution_rate",
    ]


def test_schedule_8_is_a_required_form_without_instances() -> None:
    (schedule_8,) = (form for form in _manifest().forms if form.name == "ca/schedule_8")

    assert schedule_8.required
    assert schedule_8.instances is None


def test_schedule_8_exports_the_cpp_figures_the_t1_and_on428_read() -> None:
    (schedule_8,) = (form for form in _manifest().forms if form.name == "ca/schedule_8")

    assert set(schedule_8.exports) == {
        "ca/schedule_8_cpp_base_contributions_on_return",
        "ca/schedule_8_cpp_enhanced_contributions_on_return",
        "ca/cpp_part_3_line_2",
        "ca/cpp_part_3_line_4",
        "ca/cpp_part_3_line_5",
        "ca/cpp_part_3_line_7",
        "ca/cpp_part_3_line_11",
        "ca/cpp_part_3_line_12",
        "ca/cpp_basic_exemption",
        "ca/cpp_maximum_pensionable_earnings",
        "ca/cpp_additional_maximum_pensionable_earnings",
    }


def test_the_federal_forms_are_imported_in_the_order_the_manifest_lists_them() -> None:
    names = [form.name for form in _manifest().forms]

    imported = [
        "ca/t1_employment_income",
        "ca/t1_taxable_income",
        "ca/t1_deductions_from_net_income",
        "ca/t1_tax_and_credits",
        "ca/t1_refund_or_balance_owing",
        "ca/t1_lines_copied_by_provinces",
        "ca/t1_personal_amounts_copied_by_provinces",
        "ca/schedule_2",
        "ca/schedule_5",
        "ca/schedule_6",
        "ca/schedule_7",
        "ca/schedule_15",
        "ca/schedule_8",
        "ca/schedule_9",
        "ca/schedule_9_allowable_donations",
        "ca/t2204",
        "ca/federal_worksheet_line_45200",
        "ca/take_home_average_rate",
        "ca/t691",
        "ca/take_home_marginal_rates",
    ]
    assert names[1 : 1 + len(imported)] == imported


def test_the_t1_reads_the_provincial_tax_ontario_supplies() -> None:
    (on428,) = (form for form in _manifest().forms if form.name == "ca-on/on428_tax")

    assert dict(on428.supplies) == {"ca/provincial_tax.amount": "ca-on/on428_ontario_tax_line_90"}


def test_the_ontario_manifest_declares_the_federal_inputs_by_importing_their_forms() -> None:
    own = {
        path.name
        for path in Path(tax_engine.jurisdictions.ca_on.__file__).parent.rglob("*_inputs.yaml")
    }

    assert not {name for name in own if not name.startswith(("on428_", "on_s11_"))}
    assert {
        "ca/cpp_months",
        "ca/other_employment_income",
        "ca/social_benefits_repayment",
    } <= set(inputs_of(_manifest()))


def test_on428_exports_lines_8_31_5_and_the_age_worksheet_and_on428_tax_the_rest() -> None:
    (on428,) = (form for form in _manifest().forms if form.name == "ca-on/on428")
    (on428_tax,) = (form for form in _manifest().forms if form.name == "ca-on/on428_tax")

    assert on428.title == on428_tax.title
    assert set(on428.exports) == {
        "ca-on/on428_tax_on_taxable_income_line_8",
        "ca-on/on428_credits_with_disability_line_31",
        "ca-on/on428_bracket_column_rate_line_5",
        "ca-on/worksheet_on428_age_amount_line_4",
        "ca-on/on428_age_amount_claimed_line_10",
    }
    assert set(on428_tax.exports) == {
        "ca-on/on428_ontario_tax_line_90",
        "ca-on/on428_surtax_base_line_65",
        "ca-on/on428_tax_after_lift_credit_line_86",
        "ca-on/on428_ontario_tax_reduction_line_80",
    }


def test_on428_a_exports_the_credit_and_the_reduction_of_the_part_that_applies() -> None:
    (on428_a,) = (form for form in _manifest().forms if form.name == "ca-on/on428_a")

    assert set(on428_a.exports) == {"ca-on/lift_credit", "ca-on/lift_credit_reduction"}


def test_on_s11_exports_the_line_5_claim_and_the_line_8_carry_forward() -> None:
    (on_s11,) = (form for form in _manifest().forms if form.name == "ca-on/on_s11")

    assert set(on_s11.exports) == {
        "ca-on/on_s11_amount_claimed_line_5",
        "ca-on/on_s11_carry_forward_line_8",
    }


def test_on428_s2_is_its_own_form_titled_and_exporting_line_11() -> None:
    (s2,) = (form for form in _manifest().forms if form.name == "ca-on/on428_s2")

    assert s2.title == (
        "Schedule ON(S2): Provincial Amounts Transferred from your Spouse or Common-Law Partner"
    )
    assert s2.required
    assert set(s2.exports) == {"ca-on/on428_s2_amounts_transferred_line_11"}


def _return_steps() -> list[tuple[str, dict[str, str], dict[str, Any], dict[str, str]]]:
    """The steps of the return as (name, params, consumes, produces)."""
    (default,) = (form for form in _manifest().forms if form.name == "ca-on/return")
    return [
        (step.name, dict(step.params), dict(step.consumes), dict(step.produces))
        for step in default.capabilities
    ]


def test_the_return_reads_line_65_into_its_own_artifact_and_gives_the_surtax_factor() -> None:
    # The return totals the one amount of ON428's export of line 65 (the export of another form is
    # read as a record list) into its own artifact, then `ca-on/surtax_factor` reads that artifact
    # and the datasets of lines 66 and 67. Titles, references and units are not pinned here.
    steps = _return_steps()

    assert (
        "core/record_total",
        {},
        {"records": "ca-on/on428_tax.on428_surtax_base_line_65"},
        {"output": "ca-on/ontario_surtax_base"},
    ) in steps
    assert (
        "ca-on/surtax_factor",
        {"line_66": "ca-on/surtax_line_66", "line_67": "ca-on/surtax_line_67"},
        {"base": "ca-on/ontario_surtax_base"},
        {"output": "ca-on/ontario_surtax_factor"},
    ) in steps


def test_the_return_reads_the_age_worksheet_line_4_and_the_age_amount_claimed() -> None:
    steps = _return_steps()

    assert (
        "core/record_total",
        {},
        {"records": "ca-on/on428.worksheet_on428_age_amount_line_4"},
        {"output": "ca-on/marginal_age_income_over_threshold"},
    ) in steps
    assert (
        "core/record_total",
        {},
        {"records": "ca-on/on428.on428_age_amount_claimed_line_10"},
        {"output": "ca-on/marginal_age_amount_claimed"},
    ) in steps


def test_the_age_credit_rate_is_added_to_the_bracket_rate_before_the_contribution_credit() -> None:
    # The age amount's fall is tax at the credit rate, so it enters with the credits, before the
    # surtax factor: bracket rate plus the age credit rate, less the credit on the contributions.
    steps = _return_steps()

    assert (
        "core/sum",
        {"rounding": "ca-on/exact_rounding"},
        {
            "parts": (
                "ca-on/marginal_ontario_bracket_rate",
                "ca-on/marginal_ontario_age_credit_rate",
            )
        },
        {"output": "ca-on/marginal_ontario_rate_before_credits"},
    ) in steps
    assert (
        "core/subtract_not_below_zero",
        {"rounding": "ca-on/exact_rounding"},
        {
            "amount": "ca-on/marginal_ontario_rate_before_credits",
            "less": "ca-on/marginal_ontario_contribution_credit_rate",
        },
        {"output": "ca-on/marginal_ontario_rate_after_credits"},
    ) in steps


def test_the_return_reads_the_on428_line_5_bracket_rate() -> None:
    assert (
        "core/record_total",
        {},
        {"records": "ca-on/on428.on428_bracket_column_rate_line_5"},
        {"output": "ca-on/ontario_bracket_rate_return"},
    ) in _return_steps()


def test_the_return_still_totals_line_167() -> None:
    assert (
        "core/record_total",
        {},
        {"records": "ca/t1_refund_or_balance_owing.refund_or_balance_owing"},
        {"output": "ca/refund_or_balance_owing"},
    ) in _return_steps()
