"""The New Brunswick 2027 datasets: each changed figure pinned once, the unchanged ones equal to
2026, and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The brackets, the credit rate and the basic personal amount are
CRA's T4127 (Jan 2027) Tables 8.1 and 8.2; the other amounts are the 2026 figures indexed by the
factor 2.6% that Table 8.2 prints for New Brunswick, to the nearest dollar, halves up.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
    new_brunswick_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    new_brunswick_packages().roots(), new_brunswick_parameter_parsers(), new_brunswick_units()
)
ROOT = new_brunswick_packages().roots()[Namespace("ca-nb")] / "parameters"
FACTOR = D("1.026")
KINDS: dict[str, ParameterKind[Any]] = {
    kind.name: kind
    for kind in (AMOUNT, AMOUNT_BY_BAND, BRACKETS, CONDITIONS, CREDIT, RATE, ROUNDING_ONLY)
}
KINDS[THRESHOLD_RATE.name] = THRESHOLD_RATE


def _get(family: str, year: int) -> Any:
    """The dataset parsed as the kind its own file names."""
    raw = yaml.safe_load((ROOT / family / f"{year}.yaml").read_text())
    return SOURCE.get(f"ca-nb/{family}", year, KINDS[raw["kind"]])


def _amount(family: str, year: int) -> Decimal:
    values = _get(family, year).values
    assert isinstance(values, (Amount, Credit))
    return values.value if isinstance(values, Amount) else values.amount


def _index(figure: Decimal) -> Decimal:
    return (figure * FACTOR).quantize(D("1"), rounding=ROUND_HALF_UP)


# (family, 2027 figure): the 2026 amount indexed, nearest dollar, halves up.
INDEXED = [
    ("age_income_threshold", "47036.00"),
    ("age_maximum", "6318.00"),
    ("eligible_dependant_amount_base", "12087.00"),
    ("eligible_dependant_amount_maximum", "10987"),
    ("spouse_amount_base", "12087.00"),
    ("spouse_amount_maximum", "10987"),
    ("low_income_reduction_base_amount", "22939"),
    ("low_income_reduction_basic", "839"),
    ("low_income_reduction_spouse", "839"),
]


T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
T4127_FAMILIES = [
    "basic_personal_amount",
    "brackets",
    "credit_rate",
    "labour_sponsored_credit_maximum",
    "s2_spouse_income_limit",
    "unused_tuition_income_limit",
    *(family for family, _ in INDEXED),
]


@pytest.mark.parametrize(("family", "figure"), INDEXED, ids=[i[0] for i in INDEXED])
def test_2027_amount_is_the_2026_amount_indexed_by_2_6_percent(family: str, figure: str) -> None:
    assert _amount(family, 2027) == D(figure)
    assert _index(_amount(family, 2026)) == D(figure)


@pytest.mark.parametrize("family", T4127_FAMILIES)
def test_2027_file_cites_t4127(family: str) -> None:
    assert T4127 in _get(family, 2027).sources


def test_2027_basic_personal_amount_is_the_t4127_table_8_2_figure() -> None:
    assert _amount("basic_personal_amount", 2027) == D("14019")
    assert _index(_amount("basic_personal_amount", 2026)) == D("14019")


def test_2027_credit_rate_and_labour_sponsored_maximum_are_the_t4127_figures() -> None:
    assert _get("credit_rate", 2027).values.value == D("0.094")
    assert _amount("labour_sponsored_credit_maximum", 2027) == D("2000")


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    got = [(b.lower, b.rate, b.tax_at_start) for b in _get("brackets", 2027).values.brackets]

    assert got == [
        (D("0"), D("0.094"), D("0.00")),
        (D("53693"), D("0.14"), D("5047.14")),
        (D("107388"), D("0.16"), D("12564.44")),
        (D("198902"), D("0.195"), D("27206.68")),
    ]


@pytest.mark.parametrize("family", ["s2_spouse_income_limit", "unused_tuition_income_limit"])
def test_2027_first_bracket_limit_follows_the_first_bracket(family: str) -> None:
    values = _get(family, 2027).values

    assert (values.threshold, values.rate.value) == (D("53693"), D("0.094"))


def test_2027_low_income_reduction_limits_follow_the_indexed_amounts() -> None:
    base = _amount("low_income_reduction_base_amount", 2027)
    basic = _amount("low_income_reduction_basic", 2027)
    maximum = _amount("low_income_reduction_maximum", 2027)
    rate = D("0.03")

    assert maximum == 2 * basic
    assert _amount("low_income_reduction_single_income_limit", 2027) == (
        (base + basic / rate).quantize(D("1"), rounding=ROUND_HALF_UP)
    )
    assert _amount("low_income_reduction_family_income_limit", 2027) == (
        (base + maximum / rate).quantize(D("1"), rounding=ROUND_HALF_UP)
    )


def test_2027_dependant_gate_pays_the_indexed_basic_reduction() -> None:
    bands = _get("low_income_reduction_dependant_gate", 2027).values.bands

    assert [(band.over, band.amount) for band in bands] == [
        (D("0"), D("0")),
        (D("0.005"), D("839")),
    ]


# Nothing is published for these, or they are a rule or a rate that is not indexed.
CARRIED = [
    "age_rate",
    "cent_rounding",
    "donations_credit_rate_line_50",
    "donations_credit_rate_line_51",
    "exact_rounding",
    "low_income_reduction_eligibility_gate",
    "low_income_reduction_family_conditions",
    "low_income_reduction_rate",
    "marginal_rate_gate",
    "political_contribution_credit_maximum",
    "s2_pension_income_amount_maximum",
    "small_business_investor_credit_maximum",
    "unused_tuition_transfer_conditions",
    "unused_tuition_transfer_maximum",
]


@pytest.mark.parametrize("family", CARRIED)
def test_2027_equals_2026_where_nothing_is_published(family: str) -> None:
    old = _get(family, 2026)
    new = _get(family, 2027)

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
