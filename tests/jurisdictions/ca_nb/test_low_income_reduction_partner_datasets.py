"""The datasets of the New Brunswick low-income reduction for a partner or an eligible dependant.

Form NB428 (CRA 5004-C, 5004-c-25e.txt): "Line 78 ... Reduction for spouse or common-law partner
Claim $802", "Line 79 ... Reduction for an eligible dependant claimed on line 30400 of your return
Claim $802", and the eligibility test "You have an eligible dependant or spouse or common-law
partner and your adjusted family income ... is less than $75,387". The 2026 figures are derived
(provisional): 818 as the basic reduction, and 22,358 + 1,636 / 0.03 = 76,891.33, so 76,891.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import NO_ROUNDING, RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
NEW_BRUNSWICK_DIR = Path(tax_engine.jurisdictions.__path__[0]) / "ca_nb"
PARAMETER_PARSERS = ParameterParserRegistry()
JurisdictionPackages((tax_engine.jurisdictions.core,)).register_parameter_parsers(PARAMETER_PARSERS)
SOURCE = YamlParameterSource({Namespace("ca-nb"): NEW_BRUNSWICK_DIR}, PARAMETER_PARSERS)
FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5004-c/5004-c-25e.txt"
INDEXATION = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-jan/t4127-01-26e.pdf"
CENTS = RoundTo(D("0.01"), RoundingMode.HALF_UP)


def _sources(year: int) -> tuple[str, ...]:
    return (FORM_TEXT,) if year == 2025 else (FORM_TEXT, INDEXATION)


def _header(family: str, year: int) -> list[str]:
    name = family.split("/")[1]
    return (NEW_BRUNSWICK_DIR / "parameters" / name / f"{year}.yaml").read_text().splitlines()


@pytest.mark.parametrize(
    ("family", "year", "amount"),
    [
        ("ca-nb/low_income_reduction_spouse", 2025, "802"),
        ("ca-nb/low_income_reduction_spouse", 2026, "818"),
        ("ca-nb/low_income_reduction_family_income_limit", 2025, "75387"),
        ("ca-nb/low_income_reduction_family_income_limit", 2026, "76891"),
    ],
)
def test_the_printed_figures(family: str, year: int, amount: str) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == CENTS
    assert data.sources == _sources(year)
    assert data.tax_year == year


@pytest.mark.parametrize(
    ("year", "amount"),
    [(2025, "802"), (2026, "818")],
)
def test_the_dependant_gate_gives_the_printed_reduction_only_above_0(
    year: int, amount: str
) -> None:
    data = SOURCE.get("ca-nb/low_income_reduction_dependant_gate", year, AMOUNT_BY_BAND)

    assert data.rounding == CENTS
    assert data.sources == _sources(year)
    assert [
        data.values.band_for(D(base)).amount for base in ("0.00", "0.005", "0.01", "10499")
    ] == [
        D("0"),
        D("0"),
        D(amount),
        D(amount),
    ]


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_family_conditions_are_an_amount_on_line_78_or_on_line_79(year: int) -> None:
    data = SOURCE.get("ca-nb/low_income_reduction_family_conditions", year, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "You have a spouse or common-law partner",
                (ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),),
            ),
            Condition(
                "You have an eligible dependant",
                (ConditionPart((ConditionTest("amount", 2, "more_than", D(0), None),)),),
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0
    assert data.rounding == NO_ROUNDING
    assert data.sources == (FORM_TEXT,)


@pytest.mark.parametrize(
    "family",
    [
        "low_income_reduction_spouse",
        "low_income_reduction_dependant_gate",
        "low_income_reduction_family_income_limit",
        "low_income_reduction_family_conditions",
    ],
)
def test_the_2026_files_are_provisional_and_state_their_derivation(family: str) -> None:
    lines = _header(f"ca-nb/{family}", 2026)

    assert lines[0].startswith("# Provisional:")
    assert lines[1].startswith("# Derivation:")
