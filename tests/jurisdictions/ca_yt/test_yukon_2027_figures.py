"""The Yukon 2027 datasets: each changed figure pinned once, the unchanged ones equal to 2026, and
every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The figures are CRA's: the indexation page "Indexation adjustment
for personal income tax and benefit amounts" and T4127 (Jan 2027) Table 8.1.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_packages,
    yukon_parameter_parsers,
    yukon_units,
)

D = Decimal
SOURCE = YamlParameterSource(yukon_packages().roots(), yukon_parameter_parsers(), yukon_units())
ROOT = yukon_packages().roots()[Namespace("ca-yt")] / "parameters"
CRA_PAGE = "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"


@pytest.mark.parametrize(
    ("family", "kind", "figure", "source"),
    [
        ("basic_personal_amount_maximum", CREDIT, "16879", T4127),
        ("age_amount_maximum", CREDIT, "9448", CRA_PAGE),
        ("medical_expenses_maximum", AMOUNT, "2966", CRA_PAGE),
    ],
)
def test_2027_single_figure(
    family: str, kind: ParameterKind[Any], figure: str, source: str
) -> None:
    data = SOURCE.get(f"ca-yt/{family}", 2027, kind)

    values = data.values
    assert isinstance(values, (Amount, Credit))
    assert (values.value if isinstance(values, Amount) else values.amount) == D(figure)
    assert data.tax_year == 2027
    assert source in data.sources


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-yt/brackets", 2027, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.064"), D("0.00")),
        (D("60044.00"), D("0.09"), D("3842.82")),
        (D("120088.00"), D("0.109"), D("9246.78")),
        (D("186157.00"), D("0.128"), D("16448.30")),
        (D("500000.00"), D("0.15"), D("56620.20")),
    ]
    assert data.values.up_to is None
    assert data.sources == (T4127,)


def test_each_2027_constant_is_the_cumulative_tax_to_the_cent() -> None:
    brackets = SOURCE.get("ca-yt/brackets", 2027, BRACKETS).values.brackets
    cumulative = D(0)
    for earlier, later in zip(brackets, brackets[1:], strict=False):
        cumulative += (later.lower - earlier.lower) * earlier.rate
        assert later.tax_at_start == cumulative.quantize(D("0.01"), rounding="ROUND_HALF_UP")


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-yt/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("60044"), D("0.064"))


CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("additional_minimum_tax_rate", RATE),
    ("business_investment_tax_credit_maximum", CREDIT),
    ("cent_rounding", ROUNDING_ONLY),
    ("credit_rate", RATE),
    ("donations_credit_rate_line_46", RATE),
    ("donations_credit_rate_line_47", RATE),
    ("exact_rounding", ROUNDING_ONLY),
    ("medical_expense_rate", RATE),
    ("minimum_tax_carryover_rate", RATE),
    ("pension_income_amount_maximum", CREDIT),
    ("political_contribution_tax_credit_maximum", CREDIT),
    ("s2_pension_income_amount_maximum", CREDIT),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-yt/{family}", 2026, kind)
    new = SOURCE.get(f"ca-yt/{family}", 2027, kind)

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


def test_2027_minimum_tax_carryover_rate_is_the_act_quotient() -> None:
    # Yukon Income Tax Act s. 6 (38) "A": 6.4 / 14 = 45.714...%, held as 45.71%.
    data = SOURCE.get("ca-yt/minimum_tax_carryover_rate", 2027, RATE)

    assert data.values == Rate(D("0.4571"))
