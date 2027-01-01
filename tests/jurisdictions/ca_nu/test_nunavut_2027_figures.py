"""The Nunavut 2027 datasets: each changed figure pinned once with its source, the unchanged ones
equal to 2026, and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The figures are CRA's T4127 (Jan 2027) Tables 8.1 and 8.2; a
Nunavut figure the table does not print is carried from 2026.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import (
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
ROOT = nunavut_packages().roots()[Namespace("ca-nu")] / "parameters"


@pytest.mark.parametrize(
    "family", ["basic_personal_amount", "eligible_dependant_amount_base", "spouse_amount_base"]
)
def test_2027_basic_amounts_are_the_t4127_table_8_2_basic_personal_amount(family: str) -> None:
    data = SOURCE.get(f"ca-nu/{family}", 2027, CREDIT)

    assert data.values == Credit(amount=D("20170"))
    assert data.tax_year == 2027
    assert T4127 in data.sources


@pytest.mark.parametrize(
    ("family", "figure"), [("age_maximum", "12876"), ("age_income_threshold", "47639")]
)
def test_2027_age_amounts_are_the_2026_figure_indexed_by_the_t4127_factor(
    family: str, figure: str
) -> None:
    data = SOURCE.get(f"ca-nu/{family}", 2027, CREDIT)

    assert data.values == Credit(amount=D(figure))
    assert T4127 in data.sources


def test_2027_disability_and_volunteer_amounts_are_the_indexed_2026_figures() -> None:
    disability = SOURCE.get("ca-nu/disability_amount_self", 2027, CREDIT)
    volunteer = SOURCE.get(
        "ca-nu/volunteer_firefighters_and_search_and_rescue_credit", 2027, CREDIT
    )

    assert disability.values == Credit(amount=D("17168"))
    assert volunteer.values == Credit(amount=D("756"))
    assert T4127 in disability.sources
    assert T4127 in volunteer.sources


def test_2027_medical_expenses_maximum_is_the_federal_ceiling() -> None:
    source = YamlParameterSource(
        nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
    )
    data = source.get("ca-nu/medical_expenses_maximum", 2027, AMOUNT)

    assert data.values == Amount(D("2966"))


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    data = SOURCE.get("ca-nu/brackets", 2027, BRACKETS)

    got = [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets]
    assert got == [
        (D("0"), D("0.04"), D("0.00")),
        (D("57252"), D("0.07"), D("2290.08")),
        (D("114503"), D("0.09"), D("6297.65")),
        (D("186156"), D("0.115"), D("12746.42")),
    ]
    assert T4127 in data.sources


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-nu/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("57252"), D("0.04"))


CHANGED = {
    "basic_personal_amount",
    "eligible_dependant_amount_base",
    "spouse_amount_base",
    "brackets",
    "s2_spouse_income_limit",
    "age_maximum",
    "age_income_threshold",
    "disability_amount_self",
    "medical_expenses_maximum",
    "volunteer_firefighters_and_search_and_rescue_credit",
}


def _families() -> list[Path]:
    return sorted(p for p in ROOT.iterdir() if p.is_dir())


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )


def _figures(lines: list[str]) -> list[str]:
    """The lines after the two header lines that are not comments, the year and the source links
    left out (a 2027 file may cite the 2027 page where 2026 cited the 2026 one)."""
    return [
        x for x in lines[2:] if not x.startswith(("#", "tax_year:", "  - https://", "sources:"))
    ]


@pytest.mark.parametrize("family", _families(), ids=lambda p: p.name)
def test_2027_file_exists_and_is_equal_to_2026_unless_a_published_figure_changed_it(
    family: Path,
) -> None:
    new = (family / "2027.yaml").read_text().splitlines()
    old = (family / "2026.yaml").read_text().splitlines()

    assert new[0].startswith("# Provisional: ")
    assert new[1].startswith("# Derivation: ")
    if family.name not in CHANGED:
        assert _figures(new) == _figures(old)
