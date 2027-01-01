"""The Ontario 2027 datasets: each figure T4127 (Jan 2027) prints pinned once, the indexed amounts
no government has published carried from 2026, and every 2027 file marked provisional.

The 2027 forms are not published. The printed figures are CRA's T4127 (Jan 2027) Tables 8.1 and 8.2.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.surcharge_tiers import SURCHARGE_TIERS
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
ROOT = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-on")] / "parameters"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"


@pytest.mark.parametrize(
    ("family", "figure"),
    [
        ("basic_personal_amount", "13261"),
        ("tax_reduction_basic", "306.00"),
        ("dependent_children_amount_line_75", "566"),
    ],
)
def test_2027_credit_figure_is_the_printed_or_indexed_one(family: str, figure: str) -> None:
    data = SOURCE.get(f"ca-on/{family}", 2027, CREDIT)

    assert isinstance(data.values, Credit)
    assert data.values.amount == D(figure)
    assert T4127 in data.sources


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-on/brackets", 2027, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0"), D("0.0505"), D("0.00")),
        (D("55023"), D("0.0915"), D("2778.66")),
        (D("110049"), D("0.1116"), D("7813.54")),
        (D("150000"), D("0.1216"), D("12272.07")),
        (D("220000"), D("0.1316"), D("20784.07")),
    ]


@pytest.mark.parametrize(
    ("family", "threshold", "rate"),
    [("surtax_line_66", "5940", "0.20"), ("surtax_line_67", "7603", "0.36")],
)
def test_2027_surtax_tier_is_the_t4127_table_8_2_threshold(
    family: str, threshold: str, rate: str
) -> None:
    tiers = SOURCE.get(f"ca-on/{family}", 2027, SURCHARGE_TIERS).values.tiers

    assert [(t.threshold, t.rate.value) for t in tiers] == [(D(threshold), D(rate))]


@pytest.mark.parametrize("family", ["s2_spouse_income_limit", "unused_tuition_income_limit"])
def test_2027_first_bracket_limit_follows_the_brackets(family: str) -> None:
    values = SOURCE.get(f"ca-on/{family}", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("55023"), D("0.0505"))


def test_2027_non_eligible_dividend_credit_rate_is_the_one_ontario_published() -> None:
    # Ontario Budget 2026 annex: reduced from 2.9863 to 1.9863 per cent effective January 1, 2027.
    data = SOURCE.get("ca-on/dividend_tax_credit_worksheet_rate_line_1", 2027, RATE)

    assert data.values == Rate(D("0.019863"))


# Indexed by T4127 (Jan 2027) Table 8.2's Ontario rate, 0.021, to the nearest dollar, half up.
INDEXED = [
    ("age_income_threshold", "47210", "48201"),
    ("age_maximum", "6342", "6475"),
    ("eligible_dependant_amount_maximum", "11029", "11261"),
    ("eligible_dependant_amount_base", "12132", "12387"),
    ("spouse_amount_maximum", "11029", "11261"),
    ("spouse_amount_base", "12132", "12387"),
    ("pension_income_amount_maximum", "1796", "1834"),
    ("s2_pension_income_amount_maximum", "1796", "1834"),
    ("medical_expense_dollar_limit", "2940", "3002"),
    ("medical_expense_adapted_van_maximum", "8813", "8998"),
    ("medical_expense_attendant_care_maximum", "17627", "17997"),
    ("medical_expense_attendant_care_death_maximum", "35253", "35993"),
    ("medical_expense_patient_move_maximum", "3525", "3599"),
]


AMOUNTS = {
    "medical_expense_dollar_limit",
    "medical_expense_adapted_van_maximum",
    "medical_expense_attendant_care_maximum",
    "medical_expense_attendant_care_death_maximum",
    "medical_expense_patient_move_maximum",
}


@pytest.mark.parametrize(("family", "old", "new"), INDEXED, ids=[i[0] for i in INDEXED])
def test_2027_indexed_amount_is_the_2026_one_times_1_021_to_the_nearest_dollar(
    family: str, old: str, new: str
) -> None:
    values = SOURCE.get(f"ca-on/{family}", 2027, CREDIT).values if family not in AMOUNTS else None
    got = (
        values.amount
        if values is not None
        else SOURCE.get(f"ca-on/{family}", 2027, AMOUNT).values.value
    )
    assert got == D(new)
    assert (D(old) * D("1.021")).quantize(D("1"), rounding=ROUND_HALF_UP) == D(new)


# Each carries its 2026 figure unchanged: it is a rate, rule or constant Ontario does not index.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("lift_maximum", AMOUNT),
    ("on428_line_80_conditions", CONDITIONS),
    ("health_premium_rows", AMOUNT_BY_BAND),
    ("minimum_tax_rate", RATE),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-on/{family}", 2026, kind)
    new = SOURCE.get(f"ca-on/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
