"""The Northwest Territories 2027 datasets: each changed figure pinned once with the government
page it is read from, the unchanged ones equal to 2026, and every 2027 file marked provisional
with a derivation.

The 2027 forms are not published. The figures are T4127 (Jan 2027) Tables 8.1 and 8.2; the
indexed amounts are the 2026 figure x 1.026 (the Northwest Territories index rate), to the
nearest dollar half up.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

import pytest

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
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
PACKAGES = northwest_territories_packages()
SOURCE = YamlParameterSource(
    PACKAGES.roots(), northwest_territories_parameter_parsers(), northwest_territories_units()
)
ROOT = PACKAGES.roots()[Namespace("ca-nt")] / "parameters"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"

# (family, kind, 2027 figure): T4127 Table 8.2 as printed, or the 2026 figure indexed by 0.026.
SINGLE: list[tuple[str, ParameterKind[Any], str]] = [
    ("basic_personal_amount", CREDIT, "18672"),
    ("spouse_amount_base", CREDIT, "18672.00"),
    ("eligible_dependant_amount_base", CREDIT, "18672.00"),
    ("age_income_threshold", CREDIT, "47639.00"),
    ("age_maximum", CREDIT, "9133.00"),
    ("disability_amount_self", CREDIT, "15142"),
    ("medical_expenses_maximum", AMOUNT, "2966"),
]


@pytest.mark.parametrize(("family", "kind", "figure"), SINGLE, ids=[s[0] for s in SINGLE])
def test_2027_single_figure(family: str, kind: ParameterKind[Any], figure: str) -> None:
    data = SOURCE.get(f"ca-nt/{family}", 2027, kind)

    values = data.values
    assert isinstance(values, (Amount, Credit))
    assert (values.value if isinstance(values, Amount) else values.amount) == D(figure)
    assert data.tax_year == 2027
    assert T4127 in data.sources


@pytest.mark.parametrize(
    ("family", "kind"),
    [
        ("age_income_threshold", CREDIT),
        ("age_maximum", CREDIT),
        ("disability_amount_self", CREDIT),
    ],
)
def test_2027_indexed_amount_is_the_2026_amount_times_1_026_to_the_nearest_dollar(
    family: str, kind: ParameterKind[Any]
) -> None:
    def figure(year: int) -> Decimal:
        values = SOURCE.get(f"ca-nt/{family}", year, kind).values
        assert isinstance(values, (Amount, Credit))
        return values.value if isinstance(values, Amount) else values.amount

    assert figure(2027) == (figure(2026) * D("1.026")).quantize(D("1"), ROUND_HALF_UP)


def test_2027_medical_expenses_maximum_is_indexed_from_the_unrounded_2026_amount() -> None:
    federal = SOURCE.get("ca/medical_threshold_ceiling", 2027, AMOUNT)

    unrounded_2026 = D("2890.48")
    assert (unrounded_2026 * D("1.026")).quantize(D("1"), ROUND_HALF_UP) == D("2966")
    assert SOURCE.get("ca-nt/medical_expenses_maximum", 2027, AMOUNT).values == federal.values


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-nt/brackets", 2027, BRACKETS)

    got = [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets]
    assert got == [
        (D("0.00"), D("0.059"), D("0.00")),
        (D("54381.00"), D("0.086"), D("3208.48")),
        (D("108765.00"), D("0.122"), D("7885.50")),
        (D("176827.00"), D("0.1405"), D("16189.07")),
    ]


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-nt/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("54381"), D("0.059"))


# Each carries its 2026 figure unchanged: nothing is published, or the figure is not indexed.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("credit_rate", RATE),
    ("donations_credit_rate_line_48", RATE),
    ("donations_credit_rate_line_49", RATE),
    ("medical_expense_rate", RATE),
    ("cost_of_living_credit_maximum", AMOUNT),
    ("cost_of_living_supplement_self", CREDIT),
    ("cost_of_living_supplement_spouse", CREDIT),
    ("pension_income_amount_maximum", CREDIT),
    ("s2_pension_income_amount_maximum", CREDIT),
    ("political_contribution_tax_credit_maximum", CREDIT),
    ("nt479_line_20_conditions", CONDITIONS),
    ("nt428_line_16_conditions", CONDITIONS),
    ("cent_rounding", ROUNDING_ONLY),
    ("exact_rounding", ROUNDING_ONLY),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-nt/{family}", 2026, kind)
    new = SOURCE.get(f"ca-nt/{family}", 2027, kind)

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
