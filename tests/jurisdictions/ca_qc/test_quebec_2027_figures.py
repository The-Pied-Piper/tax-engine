"""The Quebec 2027 datasets: each changed figure pinned once with the government page it is read
from, the unchanged ones equal to 2026, and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The figures are Quebec Finance's "Parametres du regime
d'imposition des particuliers, annee d'imposition 2027" (Dec 2026), Tables 3 and 4, and CRA's
T4127 (Jan 2027) Tables 8.2 to 8.8 for the QPP, QPIP and Quebec EI figures. The Canada workers
benefit amounts of Quebec's own Schedule 6 are derived (2025 form amount x 1.02 x 1.026).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package

ROOT = Path(ca_qc_package.__file__).parent / "parameters"


def load(family: str, year: int) -> dict[str, Any]:
    data = yaml.safe_load((ROOT / family / f"{year}.yaml").read_text())
    assert isinstance(data, dict)
    return data


# (family, key, 2027 figure): Quebec Finance Table 3, T4127 Tables 8.3 to 8.8, the CRA page.
FIGURES: list[tuple[str, str, str]] = [
    ("tp1_basic_personal_amount_line_350", "amount", "19549"),
    ("schedule_b_age_amount_line_22", "amount", "4112"),
    ("schedule_b_living_alone_amount_line_20", "amount", "2240"),
    ("schedule_b_threshold_line_16", "amount", "44310"),
    ("work_chart_201_maximum", "amount", "1495"),
    ("work_premium_income_ceiling", "amount", "13132"),
    ("work_premium_reduction_threshold", "amount", "13132"),
    ("work_premium_income_ceiling_with_spouse", "amount", "20334"),
    ("work_premium_reduction_threshold_with_spouse", "amount", "20334"),
    ("tp752_pc_line_15", "amount", "7895"),
    ("tp752_pc_line_16_maximum", "amount", "13155"),
    ("tp752_pc_line_37", "amount", "59475"),
    ("cwb_secondary_earner_exemption_maximum", "amount", "17148"),
    ("ei_premium", "rate", "0.0129"),
    ("ei_premium", "upper", "70800"),
    ("ei_premium", "maximum", "913.32"),
    ("ppip_premium", "upper", "106000"),
    ("ppip_premium", "maximum", "455.80"),
    ("tp1_line_97_qpip_premium", "upper", "106000"),
    ("tp1_line_97_qpip_premium", "maximum", "455.80"),
    ("ppip_premium_maximum", "amount", "455.80"),
    ("tp1_line_457_maximum_premium", "amount", "455.80"),
    ("qpp_line_11_base_contribution", "upper", "73200"),
    ("qpp_line_11_base_contribution", "maximum", "3879.60"),
    ("schedule_u_line_10_maximum", "amount", "4611.60"),
    ("schedule_u_line_12_maximum", "amount", "76700"),
    ("tp1_line_98_1_pensionable_salary", "upper", "87400"),
    ("tp1_line_98_1_pensionable_salary", "maximum", "87400"),
    ("tp1_line_98_2_additional_qpp_contribution", "upper", "10700"),
    ("tp1_line_98_2_additional_qpp_contribution", "maximum", "428"),
    ("cwb_maximum", "amount", "3989"),
    ("cwb_maximum_with_eligible_dependant", "amount", "2139"),
    ("cwb_maximum_with_eligible_spouse", "amount", "6220"),
    ("cwb_maximum_with_eligible_spouse_and_dependant", "amount", "3985"),
    ("cwb_reduction_threshold", "amount", "14829"),
    ("cwb_reduction_threshold_with_eligible_dependant", "amount", "15009"),
    ("cwb_reduction_threshold_with_eligible_spouse", "amount", "22801"),
    ("cwb_reduction_threshold_with_eligible_spouse_and_dependant", "amount", "23032"),
    ("schedule_k_line_83_maximum", "amount", "789"),
    ("schedule_k_line_87_maximum", "amount", "789.00"),
    ("schedule_k_line_94_maximum", "amount", "789.00"),
    ("schedule_k_monthly_amount_box_60", "amount", "65.75"),
    ("schedule_k_monthly_amount_box_74", "amount", "65.75"),
    ("solidarity_qst_base_amount", "amount", "374"),
    ("solidarity_qst_spouse_amount", "amount", "374"),
    ("solidarity_living_alone_amount", "amount", "177"),
    ("solidarity_housing_couple_amount", "amount", "935"),
    ("solidarity_housing_multiple_amount", "amount", "935"),
    ("solidarity_housing_single_amount", "amount", "769"),
    ("solidarity_housing_child_amount", "amount", "163"),
    ("solidarity_housing_shared_custody_child_amount", "amount", "81.50"),
    ("solidarity_reduction_threshold", "amount", "44555"),
]


@pytest.mark.parametrize(
    ("family", "key", "figure"), FIGURES, ids=[f"{f[0]}.{f[1]}" for f in FIGURES]
)
def test_2027_figure_is_the_published_one(family: str, key: str, figure: str) -> None:
    data = load(family, 2027)

    assert data[key] == figure
    assert data["tax_year"] == 2027


def test_2027_work_chart_401_brackets_are_the_published_thresholds_with_cumulative_tax() -> None:
    brackets = load("brackets_work_chart_401", 2027)["brackets"]

    assert [(b["from"], b["rate"], b["tax_at_start"]) for b in brackets] == [
        ("0.00", "0.14", "0.00"),
        ("56055.00", "0.19", "7847.70"),
        ("112105.00", "0.24", "18499.60"),
        ("136410.00", "0.2575", "24456.40"),
    ]


def test_2027_health_services_fund_thresholds_are_the_published_ones() -> None:
    brackets = load("tp1_schedule_f_brackets", 2027)["brackets"]
    rows = load("tp1_schedule_f_maximum", 2027)["rows"]

    assert [b["from"] for b in brackets] == ["19085.00", "66380.00"]
    assert [r["over"] for r in rows] == ["0", "19085"]


@pytest.mark.parametrize(
    ("family", "annual"),
    [
        ("schedule_u_line_14_1_maximum_pensionable_earnings", "76700.00"),
        ("schedule_u_line_18_8_additional_maximum_pensionable_earnings", "87400.00"),
    ],
)
def test_2027_qpp_monthly_rows_end_at_the_annual_figure(family: str, annual: str) -> None:
    amounts = load(family, 2027)["amounts"]

    assert amounts["0"] == "0.00"
    assert amounts["12"] == annual


# Each carries its 2026 figures unchanged (sources aside): nothing is published, or the figure is
# not indexed.
CARRIED = [
    "cent_rounding",
    "cwb_base_amount",
    "cwb_base_amount_with_eligible_spouse",
    "cwb_eligible_dependant_conditions",
    "cwb_eligible_spouse_conditions",
    "cwb_filer_conditions",
    "cwb_rate",
    "cwb_rate_with_eligible_dependant",
    "cwb_rate_with_eligible_spouse_and_dependant",
    "cwb_reduction_rate",
    "cwb_resided_with_partner_conditions",
    "cwb_spouse_works_more_conditions",
    "educator_credit_rate",
    "educator_supplies_maximum",
    "exact_rounding",
    "ppip_premium_line_91_conditions",
    "ppip_premium_zero",
    "schedule_b_line_20_conditions",
    "schedule_b_line_31_rate",
    "schedule_k_brackets",
    "schedule_k_brackets_with_spouse",
    "schedule_k_had_dependent_child_conditions",
    "schedule_k_line_41_amount",
    "schedule_k_line_41_with_spouse_amount",
    "schedule_k_line_42_more_than_one_child_amount",
    "schedule_k_line_42_one_child_amount",
    "schedule_k_line_44_more_than_one_child_amount",
    "schedule_k_line_44_one_child_amount",
    "schedule_k_month_months",
    "schedule_k_months_and_situations_conditions",
    "schedule_k_months_and_situations_minimum",
    "schedule_k_months_in_year_line_85",
    "schedule_k_more_than_one_dependent_child_conditions",
    "schedule_k_no_spouse_conditions",
    "schedule_k_pays_spouse_premium_conditions",
    "schedule_k_spouse_months_and_situations_conditions",
    "schedule_k_spouse_other_situations_without_months_conditions",
    "schedule_u_line_15_rate",
    "schedule_u_line_21_rate",
    "solidarity_living_alone_or_with_spouse_maximum",
    "solidarity_occupants_conditions",
    "solidarity_reduction_rate",
    "solidarity_reduction_rate_one_component",
    "tp1_line_377_1_rate",
    "tp1_line_389_rate",
    "tp1_line_397_rate",
    "tp1_line_457_conditions",
    "tp1_zero_line_474_475",
    "tp752_pc_line_35_rate",
    "tp752_pc_line_39_rate",
    "tp752_pc_line_48_rate",
    "work_chart_201_rate",
    "work_chart_414_line_10_rate",
    "work_chart_414_line_11_rate",
    "work_chart_414_line_14_maximum",
    "work_chart_414_line_1_maximum",
    "work_chart_414_line_2_limit",
    "work_premium_rate_designated_child",
    "work_premium_rate_designated_child_with_spouse",
    "work_premium_reduction_rate",
    "work_premium_supplement_amount",
    "work_premium_rate",
    "work_premium_exempt_amount",
    "work_premium_exempt_amount_with_spouse",
    "quebec_abatement_rate",
    "schedule_u_line_11_rate",
    "schedule_u_line_17_2_rate",
    "schedule_u_line_13_personal_qpp_exemption",
]


@pytest.mark.parametrize("family", CARRIED)
def test_2027_equals_2026_where_nothing_is_published(family: str) -> None:
    old, new = load(family, 2026), load(family, 2027)

    assert {**new, "sources": None} == {**old, "tax_year": 2027, "sources": None}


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
    old, new = load(family, 2026), load(family, 2027)

    assert repr(old["conditions"]).replace(f"'{year_in_2026}'", f"'{year_in_2027}'") == repr(
        new["conditions"]
    )


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
