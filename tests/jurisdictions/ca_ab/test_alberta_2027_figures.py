"""The Alberta 2027 datasets: each changed figure pinned once with how it is read, the unchanged
ones equal to 2026, and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. Published figures are T4127 (Jan 2027) Tables 8.1 and 8.2 and the
K5P formula; the rest are the 2025 form figure indexed by Alberta's 2% (T4127 Table 8.2, index rate
0.020), rounded to the nearest dollar, halves up; the Schedule 6 figures are the 2026 file indexed
by the federal factor 1.026 and rounded down, as the 2026 Schedule 6 ruling and CRA's federal
figures do.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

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
from tests.jurisdictions.ca_ab.support import (
    alberta_packages,
    alberta_parameter_parsers,
    alberta_units,
)

D = Decimal
PACKAGES = alberta_packages()
SOURCE = YamlParameterSource(PACKAGES.roots(), alberta_parameter_parsers(), alberta_units())
ROOT = PACKAGES.roots()[Namespace("ca-ab")] / "parameters"
PROVISIONAL_PREFIX = "# Provisional: "
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"

# (family, kind, 2027 figure)
SINGLE: list[tuple[str, ParameterKind[Any], str]] = [
    ("basic_personal_amount", CREDIT, "23225"),
    ("spouse_amount_base", CREDIT, "23225.00"),
    ("eligible_dependant_amount_base", CREDIT, "23225.00"),
    ("supplemental_credit_base", CREDIT, "4993.92"),
    ("age_income_threshold", CREDIT, "48179.00"),
    ("age_maximum", CREDIT, "6472.00"),
    ("medical_expense_dollar_limit", AMOUNT, "3001"),
    ("pension_income_amount_maximum", CREDIT, "1788"),
    ("schedule_ab_s2_pension_income_amount_maximum", CREDIT, "1788"),
    ("cwb_maximum", CREDIT, "1831"),
    ("cwb_maximum_with_eligible_spouse_or_dependant", CREDIT, "2740"),
    ("cwb_reduction_threshold", CREDIT, "27375"),
    ("cwb_reduction_threshold_with_eligible_spouse_or_dependant", CREDIT, "34296"),
]


@pytest.mark.parametrize(("family", "kind", "figure"), SINGLE, ids=[s[0] for s in SINGLE])
def test_2027_single_figure(family: str, kind: ParameterKind[Any], figure: str) -> None:
    data = SOURCE.get(f"ca-ab/{family}", 2027, kind)

    values = data.values
    assert isinstance(values, (Amount, Credit))
    assert (values.value if isinstance(values, Amount) else values.amount) == D(figure)
    assert data.tax_year == 2027
    assert T4127 in data.sources


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    low = SOURCE.get("ca-ab/brackets_lines_2_to_8", 2027, BRACKETS).values
    high = SOURCE.get("ca-ab/brackets_lines_9_to_15", 2027, BRACKETS).values

    got = [(b.lower, b.rate, b.tax_at_start) for b in (*low.brackets, *high.brackets)]
    assert low.up_to == D("188813")
    assert got == [
        (D("0"), D("0.08"), D("0.00")),
        (D("62424"), D("0.10"), D("4993.92")),
        (D("157344"), D("0.12"), D("14485.92")),
        (D("188813"), D("0.13"), D("18262.20")),
        (D("251750"), D("0.14"), D("26444.01")),
        (D("377625"), D("0.15"), D("44066.51")),
    ]


def test_2027_s2_limit_is_the_top_of_the_first_bracket() -> None:
    values = SOURCE.get("ca-ab/schedule_ab_s2_taxable_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("62424"), D("0.08"))


# Each carries its 2026 figure unchanged: nothing is published, or the figure is not indexed.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("credit_rate", RATE),
    ("cwb_base_amount", CREDIT),
    ("cwb_rate", RATE),
    ("dividend_tax_credit_worksheet_rate_line_1", RATE),
    ("dividend_tax_credit_worksheet_rate_line_2", RATE),
    ("donations_credit_rate_line_55", RATE),
    ("donations_credit_rate_line_56", RATE),
    ("medical_expense_rate", RATE),
    ("minimum_tax_rate", RATE),
    ("political_contributions_tax_credit_maximum", CREDIT),
    ("supplemental_credit_rate", RATE),
    ("ab428_line_23_claim_allowed_minimum", AMOUNT),
    ("ab428_line_23_conditions", CONDITIONS),
    ("marginal_rate_gate", AMOUNT_BY_BAND),
    ("cent_rounding", ROUNDING_ONLY),
    ("exact_rounding", ROUNDING_ONLY),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-ab/{family}", 2026, kind)
    new = SOURCE.get(f"ca-ab/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith(PROVISIONAL_PREFIX)
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )
