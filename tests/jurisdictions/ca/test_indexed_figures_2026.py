"""The 2026 federal figures taken from the CRA page "Indexation adjustment for personal income
tax and benefit amounts", each pinned once with its source and provisional header.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
)
CRA_PAGE = "https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html"
PROVISIONAL_HEADER = (
    '# Provisional: taken from the CRA page "Indexation adjustment for personal income tax and '
    'benefit amounts" (2026); to be confirmed against the 2026 form text when CRA publishes it.'
)
FIGURES: list[tuple[str, ParameterKind[Any], str]] = [
    ("medical_threshold_ceiling", AMOUNT, "2890"),
    ("disability_self_base_amount", CREDIT, "10341.00"),
    ("disability_self_supplement_maximum", CREDIT, "6032.00"),
    ("disability_self_care_threshold", CREDIT, "3533.00"),
    ("spouse_caregiver_maximum", AMOUNT, "8773"),
    ("spouse_return_basic_personal_amount_maximum", CREDIT, "16452"),
    ("spouse_return_age_amount_maximum", CREDIT, "9208"),
    ("spouse_return_disability_amount_maximum", CREDIT, "16373"),
    ("amt_basic_exemption", CREDIT, "181440.00"),
    ("medical_supplement_threshold", CREDIT, "33960"),
    ("medical_supplement_maximum", AMOUNT, "1534"),
    ("medical_supplement_working_income_minimum", CREDIT, "4478"),
]


@pytest.mark.parametrize(("name", "kind", "amount"), FIGURES, ids=[f[0] for f in FIGURES])
def test_2026_figure_is_the_published_one(name: str, kind: ParameterKind[Any], amount: str) -> None:
    data = SOURCE.get(f"ca/{name}", 2026, kind)

    values = data.values
    figure = values.value if isinstance(values, Amount) else values.amount
    assert figure == D(amount)
    assert data.sources == (CRA_PAGE,)
    assert data.tax_year == 2026


@pytest.mark.parametrize("name", [f[0] for f in FIGURES])
def test_2026_file_opens_with_the_provisional_header_and_a_derivation(name: str) -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca")]
    lines = (root / "parameters" / name / "2026.yaml").read_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1].startswith("# Derivation: ")
