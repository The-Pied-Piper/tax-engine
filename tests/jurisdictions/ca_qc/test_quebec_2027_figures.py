"""The Quebec 2027 datasets: each changed figure pinned once with the government document it is
read from, the unchanged ones equal to 2026, and every 2027 file marked provisional with a
derivation.

The 2027 forms are not published. The figures are Quebec Finance's "Parametres du regime
d'imposition des particuliers, annee d'imposition 2027" (Dec 2026, Table 3) and CRA's T4127
(Jan 2027) Tables 8.2 to 8.8 for the QPP, QPIP and Quebec EI figures. The Canada workers benefit
maximums of Quebec's own Schedule 6 follow its line 21 rule from the Table 3 work premium
thresholds; its reduction thresholds and the solidarity credit amounts are carried from 2026.
"""

from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import AMOUNT_BY_COUNT
from tax_engine.jurisdictions.ca.parameter_shapes.contribution_tier import (
    CONTRIBUTION_TIER,
    ContributionTier,
)

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
QF3 = (
    "https://www.finances.gouv.qc.ca/Budget_et_mise_a_jour/maj/documents/AUTFR_RegimeImpot2027.pdf"
)
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
CRA_PAGE = "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html"
PROVISIONAL_PREFIX = "# Provisional: "
ROOT = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-qc")] / "parameters"

# (family, kind, 2027 figure, source): Quebec Finance Table 3, T4127 Tables 8.3 to 8.8, the CRA
# page; the RAMQ premium rows carry the July 2026 maximum 789 (no source document saved).
SINGLE: list[tuple[str, ParameterKind[Any], str, str | None]] = [
    ("tp1_basic_personal_amount_line_350", CREDIT, "19549", QF3),
    ("schedule_b_age_amount_line_22", CREDIT, "4112", QF3),
    ("schedule_b_living_alone_amount_line_20", CREDIT, "2240", QF3),
    ("schedule_b_threshold_line_16", CREDIT, "44310", QF3),
    ("work_chart_201_maximum", AMOUNT, "1495", QF3),
    ("work_premium_income_ceiling", CREDIT, "13132", QF3),
    ("work_premium_reduction_threshold", CREDIT, "13132", QF3),
    ("work_premium_income_ceiling_with_spouse", CREDIT, "20334", QF3),
    ("work_premium_reduction_threshold_with_spouse", CREDIT, "20334", QF3),
    ("tp752_pc_line_15", CREDIT, "7895", QF3),
    ("tp752_pc_line_16_maximum", AMOUNT, "13155", QF3),
    ("tp752_pc_line_37", CREDIT, "59475", QF3),
    ("cwb_secondary_earner_exemption_maximum", AMOUNT, "17148", CRA_PAGE),
    ("ppip_premium_maximum", CREDIT, "455.80", T4127),
    ("tp1_line_457_maximum_premium", CREDIT, "455.80", T4127),
    ("schedule_u_line_10_maximum", AMOUNT, "4611.60", T4127),
    ("schedule_u_line_12_maximum", AMOUNT, "76700", T4127),
    ("schedule_k_line_83_maximum", CREDIT, "789", None),
    ("schedule_k_line_87_maximum", CREDIT, "789", None),
    ("schedule_k_line_94_maximum", CREDIT, "789", None),
    ("schedule_k_monthly_amount_box_60", CREDIT, "65.75", None),
    ("schedule_k_monthly_amount_box_74", CREDIT, "65.75", None),
    ("cwb_maximum", CREDIT, "4003.04", QF3),
    ("cwb_maximum_with_eligible_dependant", CREDIT, "2146.40", QF3),
    ("cwb_maximum_with_eligible_spouse", CREDIT, "6241.78", QF3),
    ("cwb_maximum_with_eligible_spouse_and_dependant", CREDIT, "3999.43", QF3),
]


@pytest.mark.parametrize(("family", "kind", "figure", "source"), SINGLE, ids=[s[0] for s in SINGLE])
def test_2027_single_figure(
    family: str, kind: ParameterKind[Any], figure: str, source: str | None
) -> None:
    data = SOURCE.get(f"ca-qc/{family}", 2027, kind)

    values = data.values
    assert isinstance(values, (Amount, Credit))
    assert (values.value if isinstance(values, Amount) else values.amount) == D(figure)
    assert data.tax_year == 2027
    if source is not None:
        assert any(source in entry for entry in data.sources)


@pytest.mark.parametrize(
    ("maximum", "rate", "threshold", "base"),
    [
        ("", "", "", ""),
        ("_with_eligible_spouse", "", "_with_spouse", "_with_eligible_spouse"),
        ("_with_eligible_dependant", "_with_eligible_dependant", "", ""),
        (
            "_with_eligible_spouse_and_dependant",
            "_with_eligible_spouse_and_dependant",
            "_with_spouse",
            "_with_eligible_spouse",
        ),
    ],
    ids=["single", "spouse", "dependant", "spouse-and-dependant"],
)
def test_2027_cwb_maximum_is_the_rate_on_the_work_premium_threshold_less_the_base(
    maximum: str, rate: str, threshold: str, base: str
) -> None:
    def credit(family: str) -> Decimal:
        values = SOURCE.get(f"ca-qc/{family}", 2027, CREDIT).values
        assert isinstance(values, Credit)
        return values.amount

    percentage = SOURCE.get(f"ca-qc/cwb_rate{rate}", 2027, RATE).values.value
    over = credit(f"work_premium_reduction_threshold{threshold}") - credit(f"cwb_base_amount{base}")

    assert credit(f"cwb_maximum{maximum}") == (percentage * over).quantize(
        D("0.01"), rounding=ROUND_HALF_UP
    )


def test_2027_work_chart_401_brackets_are_the_published_thresholds_with_cumulative_tax() -> None:
    brackets = SOURCE.get("ca-qc/brackets_work_chart_401", 2027, BRACKETS).values.brackets

    assert [(b.lower, b.rate) for b in brackets] == [
        (D("0"), D("0.14")),
        (D("56055"), D("0.19")),
        (D("112105"), D("0.24")),
        (D("136410"), D("0.2575")),
    ]
    tax = D("0")
    for before, after in zip(brackets, brackets[1:], strict=False):
        tax += (after.lower - before.lower) * before.rate
        assert after.tax_at_start == tax
    assert brackets[-1].tax_at_start == D("24330.40")


def test_2027_health_services_fund_thresholds_are_the_published_ones() -> None:
    brackets = SOURCE.get("ca-qc/tp1_schedule_f_brackets", 2027, BRACKETS).values.brackets
    bands = SOURCE.get("ca-qc/tp1_schedule_f_maximum", 2027, AMOUNT_BY_BAND).values.bands

    assert [b.lower for b in brackets] == [D("19085"), D("66380")]
    assert [band.over for band in bands] == [D("0"), D("19085")]


TIERS = [
    ("ei_premium", "0.0129", "0", "70800", "913.32"),
    ("ppip_premium", "0.0043", "0", "106000", "455.80"),
    ("tp1_line_97_qpip_premium", "0.0043", "0", "106000", "455.80"),
    ("qpp_line_11_base_contribution", "0.053", "0", "73200", "3879.60"),
    ("tp1_line_98_1_pensionable_salary", "1", "0", "87400", "87400"),
    ("tp1_line_98_2_additional_qpp_contribution", "0.04", "0", "10700", "428"),
]


@pytest.mark.parametrize(
    ("family", "rate", "lower", "upper", "maximum"), TIERS, ids=[t[0] for t in TIERS]
)
def test_2027_contribution_tier_maximum_is_the_printed_one_and_the_full_band_at_the_rate(
    family: str, rate: str, lower: str, upper: str, maximum: str
) -> None:
    tier = SOURCE.get(f"ca-qc/{family}", 2027, CONTRIBUTION_TIER).values

    assert isinstance(tier, ContributionTier)
    assert (tier.rate.value, tier.lower, tier.upper, tier.maximum) == (
        D(rate),
        D(lower),
        D(upper),
        D(maximum),
    )
    assert (tier.upper - tier.lower) * tier.rate.value == tier.maximum


@pytest.mark.parametrize(
    ("family", "annual"),
    [
        ("schedule_u_line_13_personal_qpp_exemption", "3500"),
        ("schedule_u_line_14_1_maximum_pensionable_earnings", "76700"),
        ("schedule_u_line_18_8_additional_maximum_pensionable_earnings", "87400"),
    ],
)
def test_2027_qpp_monthly_proration_is_the_annual_figure_over_12_per_month(
    family: str, annual: str
) -> None:
    rows = dict(SOURCE.get(f"ca-qc/{family}", 2027, AMOUNT_BY_COUNT).values.rows)

    assert rows[0] == D("0")
    assert rows[12] == D(annual)
    assert all(rows[n] == (D(annual) * n / 12).quantize(D("0.01")) for n in range(1, 12))


def test_2027_schedule_b_line_20_limit_is_the_sum_of_the_2027_amounts_over_18_75_percent() -> None:
    condition = repr(SOURCE.get("ca-qc/schedule_b_line_20_conditions", 2027, CONDITIONS).values)
    limit = (D("2240") + D("4112") + D("3653") + D("2765")) / D("0.1875")

    assert limit.to_integral_value(rounding=ROUND_CEILING) == D("68107")
    assert "68107" in condition
    assert "64699" not in condition


# Each carries its 2026 figure unchanged: nothing is published, or the figure is not indexed.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("schedule_k_monthly_amount_box_61", CREDIT),
    ("schedule_k_monthly_amount_box_75", CREDIT),
    ("cent_rounding", ROUNDING_ONLY),
    ("cwb_base_amount", CREDIT),
    ("cwb_base_amount_with_eligible_spouse", CREDIT),
    ("cwb_eligible_dependant_conditions", CONDITIONS),
    ("cwb_eligible_spouse_conditions", CONDITIONS),
    ("cwb_filer_conditions", CONDITIONS),
    ("cwb_rate", RATE),
    ("cwb_rate_with_eligible_dependant", RATE),
    ("cwb_rate_with_eligible_spouse_and_dependant", RATE),
    ("cwb_reduction_rate", RATE),
    ("cwb_resided_with_partner_conditions", CONDITIONS),
    ("cwb_spouse_works_more_conditions", CONDITIONS),
    ("educator_credit_rate", RATE),
    ("educator_supplies_maximum", AMOUNT),
    ("exact_rounding", ROUNDING_ONLY),
    ("ppip_premium_line_91_conditions", CONDITIONS),
    ("ppip_premium_zero", CREDIT),
    ("schedule_b_line_31_rate", RATE),
    ("schedule_k_brackets", BRACKETS),
    ("schedule_k_brackets_with_spouse", BRACKETS),
    ("schedule_k_had_dependent_child_conditions", CONDITIONS),
    ("schedule_k_line_41_amount", CREDIT),
    ("schedule_k_line_41_with_spouse_amount", CREDIT),
    ("schedule_k_line_42_more_than_one_child_amount", CREDIT),
    ("schedule_k_line_42_one_child_amount", CREDIT),
    ("schedule_k_line_44_more_than_one_child_amount", CREDIT),
    ("schedule_k_line_44_one_child_amount", CREDIT),
    ("schedule_k_month_months", AMOUNT_BY_COUNT),
    ("schedule_k_months_and_situations_conditions", CONDITIONS),
    ("schedule_k_months_and_situations_minimum", AMOUNT),
    ("schedule_k_months_in_year_line_85", CREDIT),
    ("schedule_k_more_than_one_dependent_child_conditions", CONDITIONS),
    ("schedule_k_no_spouse_conditions", CONDITIONS),
    ("schedule_k_pays_spouse_premium_conditions", CONDITIONS),
    ("schedule_k_spouse_months_and_situations_conditions", CONDITIONS),
    ("schedule_k_spouse_other_situations_without_months_conditions", CONDITIONS),
    ("solidarity_living_alone_or_with_spouse_maximum", AMOUNT),
    ("solidarity_lived_with_spouse_conditions", CONDITIONS),
    ("solidarity_occupants_conditions", CONDITIONS),
    ("solidarity_reduction_rate", RATE),
    ("solidarity_reduction_rate_one_component", RATE),
    ("tp1_line_377_1_rate", RATE),
    ("tp1_line_389_rate", RATE),
    ("tp1_line_397_rate", RATE),
    ("tp1_line_457_conditions", CONDITIONS),
    ("tp1_zero_line_474_475", CREDIT),
    ("tp752_pc_line_35_rate", RATE),
    ("tp752_pc_line_39_rate", RATE),
    ("tp752_pc_line_48_rate", RATE),
    ("work_chart_201_rate", RATE),
    ("work_chart_414_line_10_rate", RATE),
    ("work_chart_414_line_11_rate", RATE),
    ("work_chart_414_line_14_maximum", AMOUNT),
    ("work_chart_414_line_1_maximum", AMOUNT),
    ("work_chart_414_line_2_limit", AMOUNT),
    ("work_premium_rate_designated_child", RATE),
    ("work_premium_rate_designated_child_with_spouse", RATE),
    ("work_premium_reduction_rate", RATE),
    ("work_premium_supplement_amount", CREDIT),
    ("work_premium_rate", RATE),
    ("work_premium_exempt_amount", CREDIT),
    ("work_premium_exempt_amount_with_spouse", CREDIT),
    ("quebec_abatement_rate", RATE),
    ("schedule_u_line_11_rate", RATE),
    ("schedule_u_line_17_2_rate", RATE),
    ("schedule_u_line_13_personal_qpp_exemption", AMOUNT_BY_COUNT),
    ("schedule_u_line_15_rate", RATE),
    ("schedule_u_line_21_rate", RATE),
    ("cwb_reduction_threshold", CREDIT),
    ("cwb_reduction_threshold_with_eligible_dependant", CREDIT),
    ("cwb_reduction_threshold_with_eligible_spouse", CREDIT),
    ("cwb_reduction_threshold_with_eligible_spouse_and_dependant", CREDIT),
    ("solidarity_qst_base_amount", CREDIT),
    ("solidarity_qst_spouse_amount", CREDIT),
    ("solidarity_living_alone_amount", CREDIT),
    ("solidarity_housing_couple_amount", CREDIT),
    ("solidarity_housing_multiple_amount", CREDIT),
    ("solidarity_housing_single_amount", CREDIT),
    ("solidarity_housing_child_amount", CREDIT),
    ("solidarity_housing_shared_custody_child_amount", CREDIT),
    ("solidarity_reduction_threshold", CREDIT),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-qc/{family}", 2026, kind)
    new = SOURCE.get(f"ca-qc/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize(
    ("family", "year_in_2026", "year_in_2027"),
    [
        ("age_65_or_older_conditions", 1961, 1962),
        ("age_18_or_older_conditions", 2008, 2009),
        ("cwb_age_19_or_older_conditions", 2007, 2008),
        ("qpp_not_73_or_older_conditions", 1953, 1954),
    ],
)
def test_2027_birth_year_cutoff_moves_on_one_year(
    family: str, year_in_2026: int, year_in_2027: int
) -> None:
    old = SOURCE.get(f"ca-qc/{family}", 2026, CONDITIONS).values
    new = SOURCE.get(f"ca-qc/{family}", 2027, CONDITIONS).values

    assert repr(old).replace(str(year_in_2026), str(year_in_2027)) == repr(new)


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith(PROVISIONAL_PREFIX)
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
