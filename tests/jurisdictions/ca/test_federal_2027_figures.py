"""The federal 2027 datasets: each changed figure pinned once with the government page it is read
from, the unchanged ones equal to 2026, and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The figures are CRA's: the indexation page "Indexation
adjustment for personal income tax and benefit amounts" and T4127 (Jan 2027) Tables 8.1 to 8.7.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import AMOUNT_BY_COUNT
from tax_engine.jurisdictions.ca.parameter_shapes.contribution_tier import (
    CONTRIBUTION_TIER,
    ContributionTier,
)
from tax_engine.jurisdictions.ca.parameter_shapes.taper import TAPER, Taper

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
CRA_PAGE = "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
PROVISIONAL_PREFIX = "# Provisional: "
ROOT = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")] / "parameters"

# (family, kind, 2027 figure, source): the indexation page rows and T4127 Table 8.x amounts.
SINGLE: list[tuple[str, ParameterKind[Any], str, str | None]] = [
    ("age_income_threshold", CREDIT, "47639.00", CRA_PAGE),
    ("age_maximum", CREDIT, "9448.00", CRA_PAGE),
    ("amt_basic_exemption", CREDIT, "186157.00", CRA_PAGE),
    ("canada_employment_amount", AMOUNT, "1540", CRA_PAGE),
    ("cwb_maximum", CREDIT, "1709", CRA_PAGE),
    ("cwb_maximum_with_eligible_spouse_or_dependant", CREDIT, "2943", CRA_PAGE),
    ("cwb_reduction_threshold", CREDIT, "28104", CRA_PAGE),
    ("cwb_reduction_threshold_with_eligible_spouse_or_dependant", CREDIT, "32064", CRA_PAGE),
    ("cwb_secondary_earner_exemption_maximum", AMOUNT, "17148", CRA_PAGE),
    ("disability_self_base_amount", CREDIT, "10610.00", CRA_PAGE),
    ("disability_self_care_threshold", CREDIT, "3625.00", CRA_PAGE),
    ("disability_self_supplement_maximum", CREDIT, "6189.00", CRA_PAGE),
    ("medical_supplement_maximum", AMOUNT, "1574", CRA_PAGE),
    ("medical_supplement_threshold", CREDIT, "34843", CRA_PAGE),
    ("medical_supplement_working_income_minimum", CREDIT, "4595", CRA_PAGE),
    ("medical_threshold_ceiling", AMOUNT, "2966", CRA_PAGE),
    ("spouse_caregiver_maximum", AMOUNT, "9001", CRA_PAGE),
    ("spouse_return_basic_personal_amount_maximum", CREDIT, "16879", CRA_PAGE),
    ("spouse_return_age_amount_maximum", CREDIT, "9448", CRA_PAGE),
    ("spouse_return_disability_amount_maximum", CREDIT, "16799", CRA_PAGE),
    ("donation_high_income_threshold", CREDIT, "265203.00", T4127),
    ("ei_maximum_insurable_earnings", CREDIT, "70800.00", T4127),
    ("t2204_maximum_insurable_earnings", AMOUNT, "70800.00", T4127),
    ("cpp_line_7_maximum", AMOUNT, "73200", T4127),
    ("cpp_pensionable_earnings_per_slip_maximum", AMOUNT, "87400", T4127),
    ("top_up_threshold", CREDIT, "8406.16", None),
]


@pytest.mark.parametrize(("family", "kind", "figure", "source"), SINGLE, ids=[s[0] for s in SINGLE])
def test_2027_single_figure(
    family: str, kind: ParameterKind[Any], figure: str, source: str | None
) -> None:
    data = SOURCE.get(f"ca/{family}", 2027, kind)

    values = data.values
    assert (values.value if isinstance(values, Amount) else values.amount) == D(figure)
    assert isinstance(values, (Amount, Credit))
    assert data.tax_year == 2027
    if source is not None:
        assert source in data.sources


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca/brackets", 2027, BRACKETS)

    got = [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets]
    assert got == [
        (D("0"), D("0.14"), D("0.00")),
        (D("60044"), D("0.205"), D("8406.16")),
        (D("120088"), D("0.26"), D("20715.18")),
        (D("186157"), D("0.29"), D("37893.12")),
        (D("265203"), D("0.33"), D("60816.46")),
    ]


def test_2027_basic_personal_amount_falls_from_16879_to_15214_between_the_29_and_33_brackets() -> (
    None
):
    values = SOURCE.get("ca/basic_personal_amount", 2027, TAPER).values

    assert values == Taper(D("15214"), D("1665"), D("186157"), D("79046"))
    assert values.threshold + values.range == D("265203")


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("60044"), D("0.14"))


TIERS = [
    ("cpp_line_11_base_contribution", "0.0475", "0", "73200", "3477.00"),
    ("cpp_line_12_first_additional_contribution", "0.01", "0", "73200", "732.00"),
    ("cpp_line_22_second_additional_contribution", "0.04", "0", "10700", "428.00"),
    ("ei_premium", "0.0164", "0", "70800", "1161.12"),
]


@pytest.mark.parametrize(
    ("family", "rate", "lower", "upper", "maximum"), TIERS, ids=[t[0] for t in TIERS]
)
def test_2027_contribution_tier_maximum_is_the_printed_one_and_the_full_band_at_the_rate(
    family: str, rate: str, lower: str, upper: str, maximum: str
) -> None:
    tier = SOURCE.get(f"ca/{family}", 2027, CONTRIBUTION_TIER).values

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
        ("cpp_basic_exemption", "3500"),
        ("cpp_maximum_pensionable_earnings", "76700"),
        ("cpp_additional_maximum_pensionable_earnings", "87400"),
        ("cpp_second_additional_earnings_maximum", "10700"),
    ],
)
def test_2027_cpp_monthly_proration_is_the_annual_figure_over_12_per_month(
    family: str, annual: str
) -> None:
    rows = dict(SOURCE.get(f"ca/{family}", 2027, AMOUNT_BY_COUNT).values.rows)

    assert rows[0] == D("0")
    assert rows[12] == D(annual)
    assert all(rows[n] == (D(annual) * n / 12).quantize(D("0.01")) for n in range(1, 12))


def test_2027_marginal_ei_band_ends_at_the_2027_maximum_insurable_earnings() -> None:
    tier = SOURCE.get("ca/marginal_ei_line_7_tier", 2027, CONTRIBUTION_TIER).values

    assert (tier.lower, tier.upper, tier.maximum) == (D("2000"), D("70800"), D("68800"))


# Each carries its 2026 figure unchanged: nothing is published, or the figure is not indexed.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("cwb_base_amount", CREDIT),
    ("cwb_rate", RATE),
    ("cwb_reduction_rate", RATE),
    ("cwb_reduction_rate_with_eligible_spouse_or_dependant", RATE),
    ("credit_rate", RATE),
    ("donation_net_income_rate", RATE),
    ("donations_credit_rate_line_22", RATE),
    ("federal_dividend_tax_credit_rate_line_6", RATE),
    ("federal_dividend_tax_credit_rate_line_7", RATE),
    ("fhsa_annual_amount", CREDIT),
    ("fhsa_lifetime_limit", CREDIT),
    ("medical_supplement_conditions", CONDITIONS),
    ("northern_residency_amount_per_day", AMOUNT),
    ("spouse_designated_tuition_maximum", CREDIT),
    ("spouse_return_pension_income_amount_maximum", CREDIT),
    ("t2204_exemption", CREDIT),
    ("top_up_rate", RATE),
    ("marginal_rate_rounding", ROUNDING_ONLY),
    ("cent_rounding", ROUNDING_ONLY),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca/{family}", 2026, kind)
    new = SOURCE.get(f"ca/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize(
    ("family", "year_in_2026", "year_in_2027"),
    [
        ("age_65_or_older_conditions", 1961, 1962),
        ("age_16_or_older_conditions", 2010, 2011),
        ("cpp_not_70_or_older_all_year_conditions", 1955, 1956),
        ("cwb_age_19_or_older_conditions", 2007, 2008),
        ("age_18_or_older_conditions", 2008, 2009),
        ("age_19_or_older_conditions", 2007, 2008),
        ("cpp_not_under_18_all_year_conditions", 2008, 2009),
        ("cpp_turned_18_in_year_conditions", 2008, 2009),
        ("cpp_turned_70_in_year_conditions", 1956, 1957),
    ],
)
def test_2027_birth_year_cutoff_moves_on_one_year(
    family: str, year_in_2026: int, year_in_2027: int
) -> None:
    old = SOURCE.get(f"ca/{family}", 2026, CONDITIONS).values
    new = SOURCE.get(f"ca/{family}", 2027, CONDITIONS).values

    assert repr(old).replace(str(year_in_2026), str(year_in_2027)) == repr(new)


def test_2027_birth_year_bounds_move_on_one_year() -> None:
    earliest = SOURCE.get("ca/earliest_birth_year", 2027, AMOUNT).values
    latest = SOURCE.get("ca/latest_birth_year", 2027, AMOUNT).values

    assert (earliest.value, latest.value) == (D("1907"), D("2027"))


def test_2027_oas_repayment_limit_is_the_published_threshold() -> None:
    values = SOURCE.get("ca/other_payments_line_9_over_limit_conditions", 2027, CONDITIONS).values

    assert "97801" in repr(values)
    assert "95323" not in repr(values)


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith(PROVISIONAL_PREFIX)
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
