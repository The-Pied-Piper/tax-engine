"""The 2026 British Columbia figures taken from the Government of British Columbia pages "B.C.
basic personal income tax credits" and "B.C. Provincial budget tax changes", each pinned once with
its source and provisional header.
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
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(),
    tax_engine.registrations.parameter_parsers(),
    tax_engine.registrations.units(),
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
HEADERS = {CREDITS_PAGE: CREDITS_HEADER, BUDGET_PAGE: BUDGET_HEADER}
FIGURES: list[tuple[str, ParameterKind[Any], str, str]] = [
    ("medical_expense_dollar_limit", AMOUNT, "2748", CREDITS_PAGE),
    ("age_maximum", CREDIT, "5927", CREDITS_PAGE),
    ("age_income_threshold", CREDIT, "44119", CREDITS_PAGE),
    ("basic_personal_amount", CREDIT, "13216", CREDITS_PAGE),
    ("spouse_amount_base", CREDIT, "12449.00", CREDITS_PAGE),
    ("spouse_amount_maximum", CREDIT, "11317", CREDITS_PAGE),
    ("eligible_dependant_amount_base", CREDIT, "12449.00", CREDITS_PAGE),
    ("eligible_dependant_amount_maximum", CREDIT, "11317", CREDITS_PAGE),
    ("tax_reduction_basic", CREDIT, "690", CREDITS_PAGE),
    ("tax_reduction_base_amount", CREDIT, "25570", CREDITS_PAGE),
    ("tax_reduction_rate", RATE, "0.0356", CREDITS_PAGE),
    ("dividend_tax_credit_worksheet_rate_line_1", RATE, "0.0196", CREDITS_PAGE),
    ("dividend_tax_credit_worksheet_rate_line_2", RATE, "0.12", CREDITS_PAGE),
    ("credit_rate", RATE, "0.056", BUDGET_PAGE),
    ("donations_rate_line_9", RATE, "0.056", BUDGET_PAGE),
]


@pytest.mark.parametrize(("name", "kind", "figure", "page"), FIGURES, ids=[f[0] for f in FIGURES])
def test_2026_figure_is_the_published_one(
    name: str, kind: ParameterKind[Any], figure: str, page: str
) -> None:
    data = SOURCE.get(f"ca-bc/{name}", 2026, kind)

    values = data.values
    value = values.value if isinstance(values, (Amount, Rate)) else values.amount
    assert value == D(figure)
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (page,)
    assert data.tax_year == 2026


@pytest.mark.parametrize(("name", "page"), [(f[0], f[3]) for f in FIGURES])
def test_2026_file_opens_with_the_provisional_header_and_a_derivation(name: str, page: str) -> None:
    root = tax_engine.registrations.JURISDICTIONS.roots()[Namespace("ca-bc")]
    lines = (root / "parameters" / name / "2026.yaml").read_text().splitlines()

    assert lines[0] == HEADERS[page]
    assert lines[1].startswith("# Derivation: ")
