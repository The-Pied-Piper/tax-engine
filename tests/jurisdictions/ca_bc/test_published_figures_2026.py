"""The 2026 British Columbia figures taken from the Government of British Columbia pages "B.C.
basic personal income tax credits" and "B.C. Provincial budget tax changes", each pinned once with
its source and provisional header.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.credit import CREDIT
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_bc.support import (
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    british_columbia_packages().roots(),
    british_columbia_parameter_parsers(),
    british_columbia_units(),
)
CREDITS_PAGE = "https://www2.gov.bc.ca/gov/content/taxes/income-taxes/personal/credits/basic"
BUDGET_PAGE = "https://www2.gov.bc.ca/gov/content/taxes/tax-updates/budget-changes"
CREDITS_HEADER = (
    '# Provisional: taken from the Government of British Columbia page "B.C. basic personal '
    'income tax credits" (2026 table, updated 20 April 2026, fetched 9 Dec 2026); to be '
    "confirmed against the 2026 form text when CRA publishes it."
)
BUDGET_HEADER = (
    '# Provisional: taken from the Government of British Columbia page "B.C. Provincial budget '
    'tax changes" (updated 26 February 2026, fetched 9 Dec 2026); to be confirmed against the '
    "2026 form text when CRA publishes it."
)
FIGURES: list[tuple[str, ParameterKind[Any], str, str, str]] = [
    ("medical_expense_dollar_limit", AMOUNT, "2748", CREDITS_PAGE, CREDITS_HEADER),
    ("age_maximum", CREDIT, "5927", CREDITS_PAGE, CREDITS_HEADER),
    ("age_income_threshold", CREDIT, "44119", CREDITS_PAGE, CREDITS_HEADER),
    ("basic_personal_amount", CREDIT, "13216", CREDITS_PAGE, CREDITS_HEADER),
    ("tax_reduction_basic", CREDIT, "690", CREDITS_PAGE, CREDITS_HEADER),
    ("tax_reduction_base_amount", CREDIT, "25570", CREDITS_PAGE, CREDITS_HEADER),
    ("tax_reduction_rate", RATE, "0.0356", CREDITS_PAGE, CREDITS_HEADER),
    ("dividend_tax_credit_worksheet_rate_line_1", RATE, "0.0196", CREDITS_PAGE, CREDITS_HEADER),
    ("dividend_tax_credit_worksheet_rate_line_2", RATE, "0.12", CREDITS_PAGE, CREDITS_HEADER),
    ("credit_rate", RATE, "0.056", BUDGET_PAGE, BUDGET_HEADER),
]
IDS = [f[0] for f in FIGURES]


@pytest.mark.parametrize(("name", "kind", "figure", "page", "header"), FIGURES, ids=IDS)
def test_2026_figure_is_the_published_one(
    name: str, kind: ParameterKind[Any], figure: str, page: str, header: str
) -> None:
    data = SOURCE.get(f"ca-bc/{name}", 2026, kind)

    values = data.values
    if isinstance(values, Amount):
        value = values.value
    elif isinstance(values, Rate):
        value = values.value
    else:
        value = values.amount
    assert value == D(figure)
    assert data.sources == (page,)
    assert data.tax_year == 2026


@pytest.mark.parametrize(("name", "kind", "figure", "page", "header"), FIGURES, ids=IDS)
def test_2026_file_opens_with_the_provisional_header_and_a_derivation(
    name: str, kind: ParameterKind[Any], figure: str, page: str, header: str
) -> None:
    root = british_columbia_packages().roots()[Namespace("ca-bc")]
    lines = (root / "parameters" / name / "2026.yaml").read_text().splitlines()

    assert lines[0] == header
    assert lines[1].startswith("# Derivation: ")
