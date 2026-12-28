"""The units the federal form manifests declare, as the registered returns load them.

Every amount a `ca/forms/**/*.yaml` manifest declares, as an input or as the figure of a capability,
is in Canadian dollars (`ca/cad`); the CPP months input of Schedule 8 is in `core/months`. The
exceptions are listed below, each with its reason. A figure the manifests start declaring needs a
unit or an entry in the exceptions, so a new line cannot print bare. `ca/employment_income` is
declared in the Ontario manifest, so it is not listed here.
"""

from __future__ import annotations

from collections.abc import Sequence

import pytest
import yaml

from tax_engine import registrations
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tests.federal_forms import FEDERAL_FORMS
from tests.manifest_support import inputs_of

CAD = "ca/cad"

# Declared by a ca form but not in dollars. `None` is no unit.
EXCEPTIONS: dict[str, str | None] = {
    # A rate the form holds as an amount (line 73), so dollars would be wrong.
    "ca/federal_bracket_column_rate_line_73": None,
    # Schedule 8 line A, the months of CPP contributions.
    "ca/cpp_months": "core/months",
    # The year of birth, a calendar year the T1 asks for, is a count with no unit.
    "ca/birth_year": None,
    "ca/eligible_dependant_birth_year": None,
    "ca/birth_year_checked": None,
    "ca/birth_year_not_too_late": None,
    "ca/birth_year_not_too_early": None,
    "ca/birth_month": None,
    "ca/partner_birth_year": None,
    "ca/partner_birth_year_checked": None,
    "ca/partner_birth_year_not_too_late": None,
    "ca/partner_birth_year_not_too_early": None,
    "ca/partner_age_65_or_older": None,
    "ca/schedule_2_partner_age_65_or_older": None,
    "ca/spouse_not_separated_90_days": None,
    "ca/spouse_not_separated_90_days_checked": None,
    "ca/age_65_or_older": None,
    "ca/age_19_or_older": None,
    "ca/cwb_age_19_or_older": None,
    "ca/cwb_birth_year": None,
    "ca/cwb_resided_with_partner": None,
    "ca/spouse_or_parent": None,
    # Schedule 6 line 26, the printed rates (15%; Nunavut 8% or 4%), read as rates, not money.
    "ca/cwb_reduction_rate": "core/percent",
    "ca/cwb_reduction_rate_with_eligible_spouse_or_dependant": "core/percent",
    "ca/cwb_reduction_rate_line_26": "core/percent",
    "ca/cwb_eligible_spouse_or_dependant": None,
    "ca/cwb_spouse_works_more": None,
    "ca/cwb_eligible_spouse": None,
    "ca/cwb_spouse_or_common_law_partner": None,
    "ca/cwb_parent_of_a_child": None,
    "ca/cwb_eligible_spouse_line_38101": None,
    # The Federal Worksheet for line 45200 counts (yes or no, 1 or 0), not money.
    "ca/medical_supplement_spouse_or_common_law_partner": None,
    "ca/medical_supplement_age_18_or_older": None,
    "ca/medical_supplement_not_resident_throughout_year": None,
    "ca/medical_supplement_conditions_count": None,
    "ca/cwb_eligible_spouse_checked_line_38101": None,
    "ca/cwb_eligible_dependant_line_38100": None,
    "ca/cwb_eligible_dependant_checked_line_38100": None,
    "ca/cwb_eligible_dependant": None,
    "ca/cwb_dependant_custody_and_control_child": None,
    "ca/cwb_dependant_custody_and_control_child_checked": None,
    "ca/cwb_dependant_kinship_child": None,
    "ca/cwb_dependant_kinship_child_checked": None,
    "ca/cwb_dependant_eligible_for_cwb": None,
    "ca/cwb_dependant_eligible_for_cwb_checked": None,
    "ca/cwb_dependant_died_after_june_30_not_living_with_you": None,
    "ca/cwb_dependant_died_after_june_30_not_living_with_you_checked": None,
    "ca/cwb_dependant_not_living_with_you_on_december_31": None,
    "ca/cwb_dependant_not_living_with_you_on_december_31_checked": None,
    "ca/cwb_dependant_died_on_or_before_june_30": None,
    "ca/cwb_dependant_died_on_or_before_june_30_checked": None,
    "ca/cwb_dependant_19_or_older_on_december_31": None,
    "ca/cwb_dependant_19_or_older_on_december_31_checked": None,
    "ca/cwb_dependant_partner_child": None,
    "ca/cwb_dependant_partner_child_checked": None,
    "ca/cwb_resided_with_child": None,
    "ca/cwb_resided_with_child_checked": None,
    "ca/cwb_partner_died_on_or_before_june_30": None,
    "ca/cwb_partner_died_on_or_before_june_30_checked": None,
    "ca/cwb_partner_separate_and_apart_90_days": None,
    "ca/cwb_partner_separate_and_apart_90_days_checked": None,
    "ca/cwb_partner_not_resident_throughout_year": None,
    "ca/cwb_partner_not_resident_throughout_year_checked": None,
    "ca/cwb_partner_full_time_student_more_than_13_weeks": None,
    "ca/cwb_partner_full_time_student_more_than_13_weeks_checked": None,
    "ca/cwb_partner_confined_90_days": None,
    "ca/cwb_partner_confined_90_days_checked": None,
    "ca/cwb_partner_exempt_from_income_tax": None,
    "ca/cwb_partner_exempt_from_income_tax_checked": None,
    "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death": None,
    "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked": None,
    "ca/cwb_partner_died_after_june_30_other_partner_on_december_31": None,
    "ca/cwb_partner_died_after_june_30_other_partner_on_december_31_checked": None,
    "ca/cwb_filer_not_resident_throughout_year": None,
    "ca/cwb_filer_not_resident_throughout_year_checked": None,
    "ca/cwb_filer_full_time_student_more_than_13_weeks": None,
    "ca/cwb_filer_full_time_student_more_than_13_weeks_checked": None,
    "ca/cwb_filer_confined_90_days": None,
    "ca/cwb_filer_confined_90_days_checked": None,
    "ca/cwb_filer_exempt_from_income_tax": None,
    "ca/cwb_filer_exempt_from_income_tax_checked": None,
    "ca/cwb_filer_died_on_or_before_june_30": None,
    "ca/cwb_filer_died_on_or_before_june_30_checked": None,
    "ca/cwb_filer_meets_conditions": None,
    "ca/schedule_5_spouse_or_common_law_partner": None,
    "ca/age_16_or_older": None,
    "ca/age_18_or_older": None,
    # The yes or no answers (1 or 0) that let a filer under 19 claim, counts with no unit.
    "ca/spouse_or_common_law_partner_on_december_31": None,
    "ca/spouse_or_common_law_partner_on_december_31_checked": None,
    "ca/parent_of_a_child": None,
    "ca/parent_of_a_child_checked": None,
    "ca/t1_age_65_or_older": None,
    "ca/schedule_8_birth_year": None,
    "ca/schedule_8_birth_month": None,
    "ca/cpp_turned_18_in_year": None,
    "ca/cpp_months_after_birth_month": None,
    "ca/cpp_turned_70_in_year": None,
    "ca/cpp_months_up_to_birth_month": None,
    "ca/cpp_months_by_whole_year_conditions": None,
    "ca/cpp_months_checked": None,
    "ca/cpp_not_under_18_all_year": None,
    "ca/cpp_not_70_or_older_all_year": None,
    "ca/cpp_months_line_a": "core/months",
    # Whether Schedule 5 line 30400 may be claimed beside line 30300, a 1 or 0 count with no unit.
    "ca/eligible_dependant_claim_allowed": None,
    "ca/eligible_dependant_claim_allowed_checked": None,
    "ca/partner_lived_with_supported_or_supported_by": None,
    "ca/partner_lived_with_supported_or_supported_by_checked": None,
    # The 0 or 1 flags of T2204 lines 1 and 15 are counts, not money.
    "ca/t2204_line_1_count": None,
    "ca/t2204_line_15_count": None,
    # The take-home marginal rate form works in rates (a fraction of a dollar per dollar of salary).
    "ca/marginal_federal_bracket_column_rate": "core/percent",
    "ca/marginal_federal_gate": "core/percent",
    "ca/marginal_cpp_line_5_room_gate": "core/percent",
    "ca/marginal_cpp_line_2_room_gate": "core/percent",
    "ca/marginal_cpp_base_tier_rate": "core/percent",
    "ca/marginal_cpp_first_additional_tier_rate": "core/percent",
    "ca/marginal_cpp_second_additional_tier_rate": "core/percent",
    "ca/marginal_cpp_base_rate": "core/percent",
    "ca/marginal_cpp_first_additional_rate": "core/percent",
    "ca/marginal_cpp_second_additional_rate": "core/percent",
    "ca/marginal_ei_rate": "core/percent",
    "ca/marginal_ei_premium_rate": "core/percent",
    "ca/marginal_ei_line_7_rate": "core/percent",
    "ca/marginal_federal_credit_rate": "core/percent",
    "ca/marginal_salary_gate": "core/percent",
    "ca/marginal_net_income_rate_before_cpp2": "core/percent",
    "ca/marginal_net_income_rate": "core/percent",
    "ca/marginal_credit_contribution_rate": "core/percent",
    "ca/marginal_federal_contribution_credit_rate": "core/percent",
    "ca/marginal_federal_bracket_rate": "core/percent",
    "ca/marginal_phase_down_net_income_rate": "core/percent",
    "ca/marginal_federal_bpa_reduction_rate": "core/percent",
    "ca/marginal_federal_bpa_credit_rate": "core/percent",
    "ca/marginal_age_threshold_gate": "core/percent",
    "ca/marginal_age_amount_gate": "core/percent",
    "ca/marginal_age_rate": "core/percent",
    "ca/marginal_age_reduction_rate_over_threshold": "core/percent",
    "ca/marginal_age_reduction_rate": "core/percent",
    "ca/marginal_age_phase_down_net_income_rate": "core/percent",
    "ca/marginal_federal_age_credit_rate": "core/percent",
    "ca/marginal_spouse_amount_gate": "core/percent",
    "ca/marginal_federal_spouse_credit_rate": "core/percent",
    "ca/marginal_eligible_dependant_amount_gate": "core/percent",
    "ca/marginal_federal_eligible_dependant_credit_rate": "core/percent",
    "ca/marginal_federal_rate_before_credits": "core/percent",
    "ca/marginal_federal_rate_after_credits": "core/percent",
    "ca/marginal_federal_rate": "core/percent",
    "ca/marginal_contribution_rate": "core/percent",
    # The take-home average rate form divides the deductions by the salary.
    "ca/average_tax_rate": "core/percent",
}


# Form T2222, the northern residents marginal rate form, Schedule 7 and Schedule 15 are imported by
# no return yet (the territory returns and a later return import them), so no manifest declares
# their figures; their own tests pin their units.
NOT_YET_IMPORTED = (
    "t2222",
    "take_home_marginal_rates_northern_residents",
    "schedule_7",
    "schedule_15",
)


def declared() -> dict[str, str | None]:
    """The unit expected of each figure the ca form manifests declare, in or out."""
    kinds = registrations.artifact_kinds()
    found: dict[str, str | None] = {}
    for path in sorted(FEDERAL_FORMS.rglob("*.yaml")):
        if path.parent.name in NOT_YET_IMPORTED:
            continue
        body = yaml.safe_load(path.read_text(encoding="utf-8"))
        names = [item["name"] for item in body.get("inputs") or []]
        for selection in body.get("capabilities") or []:
            names.extend(selection["produces"].values())
        for name in names:
            if name in EXCEPTIONS:
                found[name] = EXCEPTIONS[name]
            elif isinstance(kinds.kind(name), AmountKind):
                found[name] = CAD
            else:
                raise AssertionError(f"{path.name}: {name} is neither an amount nor an exception")
    return found


def units_in(manifests: Sequence[Manifest]) -> dict[str, str | None]:
    """The unit each figure of the ca forms and the returns' inputs declares, as written.

    A federal form is imported by the returns that use it (the T691 by the provinces that read it,
    not by Ontario), so the figures are read over every registered return's manifest; a form
    imported by several declares the same unit in each.
    """
    units: dict[str, str | None] = {}
    for manifest in manifests:
        units.update({name: d.unit for name, d in inputs_of(manifest).items()})
        for form in manifest.forms:
            if form.name.startswith("ca/"):
                for selection in form.capabilities:
                    for name in selection.produces.values():
                        units[name] = selection.unit
    return units


@pytest.fixture(scope="module")
def manifests() -> list[Manifest]:
    source = YamlJurisdictionSource(
        registrations.JURISDICTIONS.roots(),
        registrations.artifact_kinds(),
        registrations.units(),
    )
    return [
        source.get_jurisdiction(code).manifest_for(2025)
        for code in registrations.JURISDICTIONS.jurisdiction_codes()
    ]


def test_the_figures_are_found() -> None:
    expected = declared()

    assert len(expected) > 90
    assert list(expected.values()).count("core/months") == 2
    assert list(expected.values()).count(CAD) > 90
    assert expected["ca/employment_income"] == CAD  # the salary, declared by the T1 income form


@pytest.mark.parametrize("name", sorted(declared()))
def test_each_federal_figure_declares_its_unit(manifests: list[Manifest], name: str) -> None:
    assert units_in(manifests)[name] == declared()[name]
