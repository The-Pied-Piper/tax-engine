"""The Saskatchewan 2027 datasets: each changed figure pinned once with the government page it is
read from, the unchanged ones equal to 2026, and every 2027 file marked provisional with a
derivation.

The 2027 forms are not published. The figures are T4127 (Jan 2027) Tables 8.1 and 8.2 and the
Saskatchewan news release of 29 December 2026 (indexation 2.6%, plus the Affordability Act's $500).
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
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_sk.support import (
    saskatchewan_packages,
    saskatchewan_parameter_parsers,
    saskatchewan_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    saskatchewan_packages().roots(), saskatchewan_parameter_parsers(), saskatchewan_units()
)
ROOT = saskatchewan_packages().roots()[Namespace("ca-sk")] / "parameters"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
NEWS = "https://www.saskatchewan.ca/government/news-and-media/2026/december/29/affordability-measures-saving-saskatchewan-families-more-money-in-2027"

# (family, 2027 figure, a source that file must name): 2026 figure x 1.026 to the nearest dollar,
# plus 500 where the Affordability Act adds it; the basic amount is T4127 Table 8.2 as printed.
CREDITS = [
    ("basic_personal_amount", "21411", T4127),
    ("spouse_amount_maximum", "21411", NEWS),
    ("eligible_dependant_amount_maximum", "21411", NEWS),
    ("spouse_amount_base", "23552.00", T4127),
    ("eligible_dependant_amount_base", "23552.00", T4127),
    ("dependent_children_amount_line_18", "9075", NEWS),
    ("senior_supplementary_amount", "3136", NEWS),
    ("age_maximum", "6054.00", NEWS),
    ("age_income_threshold", "45069.00", NEWS),
]


@pytest.mark.parametrize(("family", "figure", "source"), CREDITS, ids=[c[0] for c in CREDITS])
def test_2027_credit_figure(family: str, figure: str, source: str) -> None:
    data = SOURCE.get(f"ca-sk/{family}", 2027, CREDIT)

    assert data.values == Credit(amount=D(figure))
    assert data.tax_year == 2027
    assert source in data.sources


def test_2027_medical_expense_dollar_limit_is_2735_indexed_by_2_6_percent() -> None:
    data = SOURCE.get("ca-sk/medical_expense_dollar_limit", 2027, AMOUNT)

    assert data.values.value == D("2806")


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-sk/brackets", 2027, BRACKETS)

    got = [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets]
    assert got == [
        (D("0"), D("0.105"), D("0.00")),
        (D("55950"), D("0.125"), D("5874.75")),
        (D("159856"), D("0.145"), D("18863.00")),
    ]


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-sk/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("55950"), D("0.105"))


# Each carries its 2026 figure unchanged: not indexed, or nothing published.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("credit_rate", RATE),
    ("labour_sponsored_credit_maximum", CREDIT),
    ("medical_expense_rate", RATE),
    ("minimum_tax_rate", RATE),
    ("pension_income_amount_maximum", CREDIT),
    ("political_contribution_credit_maximum", CREDIT),
    ("s2_pension_income_amount_maximum", CREDIT),
    ("donations_credit_rate_line_54", RATE),
    ("donations_credit_rate_line_55", RATE),
    ("dividend_tax_credit_worksheet_rate_line_1", RATE),
    ("dividend_tax_credit_worksheet_rate_line_2", RATE),
    ("cent_rounding", ROUNDING_ONLY),
    ("exact_rounding", ROUNDING_ONLY),
    ("eligible_dependant_claim_conditions", CONDITIONS),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-sk/{family}", 2026, kind)
    new = SOURCE.get(f"ca-sk/{family}", 2027, kind)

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
