"""The Nova Scotia 2027 datasets: each changed figure pinned once with the government page it is
read from, the unchanged ones equal to 2026, and every 2027 file marked provisional with a
derivation.

The 2027 forms are not published. The figures are Nova Scotia's page "Personal income tax rates
and indexation" (indexation 3.5%, OIC 2026-341) and T4127 (Jan 2027) Tables 8.1 and 8.2.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
    nova_scotia_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    nova_scotia_packages().roots(), nova_scotia_parameter_parsers(), nova_scotia_units()
)
ROOT = Path(__file__).parents[3] / "src/tax_engine/jurisdictions/ca_ns/parameters"
NS_PAGE = "https://www.novascotia.ca/personal-income-tax-rates-and-indexation"

# (family, 2027 figure): the page's "Non-refundable tax credits indexed" rows, and the base
# amounts that are the Act's indexed B (s.22A(2) on s.10C/10D, $12,618).
CREDITS = [
    ("basic_personal_amount", "12350"),
    ("age_maximum", "6030"),
    ("spouse_amount_maximum", "12350"),
    ("eligible_dependant_amount_maximum", "12350"),
    ("spouse_amount_base", "13269"),
    ("eligible_dependant_amount_base", "13269"),
    ("spouse_amount_income_floor", "919"),
    ("eligible_dependant_amount_income_floor", "919"),
]


@pytest.mark.parametrize(("family", "figure"), CREDITS, ids=[c[0] for c in CREDITS])
def test_2027_credit_figure(family: str, figure: str) -> None:
    data = SOURCE.get(f"ca-ns/{family}", 2027, CREDIT)

    assert data.values.amount == D(figure)
    assert data.tax_year == 2027
    assert NS_PAGE in data.sources


def test_2027_brackets_are_the_published_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-ns/brackets", 2027, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.0879"), D("0.00")),
        (D("32080.00"), D("0.1495"), D("2819.83")),
        (D("64160.00"), D("0.1667"), D("7615.79")),
        (D("100827.00"), D("0.175"), D("13728.18")),
        (D("162624.00"), D("0.21"), D("24542.66")),
    ]
    assert data.values.up_to is None


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-ns/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("32080"), D("0.0879"))


# Each equals its 2026 figure: T4127 prints it unchanged, or nothing is published for 2027.
SAME_AS_2026: list[tuple[str, ParameterKind[Any]]] = [
    ("credit_rate", RATE),
    ("donations_credit_rate_line_49", RATE),
    ("donations_credit_rate_line_50", RATE),
    ("labour_sponsored_credit_rate", RATE),
    ("labour_sponsored_credit_maximum", CREDIT),
    ("age_income_threshold", CREDIT),
    ("pension_income_amount_maximum", CREDIT),
    ("s2_pension_income_amount_maximum", CREDIT),
    ("medical_expense_dollar_limit", AMOUNT),
    ("dependent_children_amount_line_75", CREDIT),
    ("low_income_reduction_conditions", CONDITIONS),
]


@pytest.mark.parametrize(("family", "kind"), SAME_AS_2026, ids=[s[0] for s in SAME_AS_2026])
def test_2027_equals_2026_where_nothing_new_is_published(
    family: str, kind: ParameterKind[Any]
) -> None:
    old = SOURCE.get(f"ca-ns/{family}", 2026, kind)
    new = SOURCE.get(f"ca-ns/{family}", 2027, kind)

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
