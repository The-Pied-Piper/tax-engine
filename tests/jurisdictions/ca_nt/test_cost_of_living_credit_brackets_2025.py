"""The 2025 `ca-nt/cost_of_living_credit_brackets` dataset, Form NT479 (CRA 5012-TC), lines 7 to 11.

Form text (CRA_FORM_TEXT below): "Column 1: Line 5 is $12,000 or less / Column 2: Line 5 is more
than $12,000 but not more than $48,000 / Column 3: Line 5 is more than $48,000", "Line 7: 0.00 |
12,000.00 | 48,000.00", "Line 9: Rate 2.6% | 1.25% | 1%" and "Line 11: 0.00 | 312.00 | 762.00".

Each bracket holds the form's column: its lower bound (line 7), its rate (line 9) and the printed
figure of line 11, carried as printed and not recomputed. The dataset has no rounding rule (line 10
rounds in its own part). Column 3 has no upper boundary, so the schedule has no `up_to`.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.brackets import BRACKETS, BracketSchedule
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    northwest_territories_packages().roots(),
    northwest_territories_parameter_parsers(),
    northwest_territories_units(),
)
FAMILY = "ca-nt/cost_of_living_credit_brackets"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-tc/5012-tc-25e.txt"
COLUMNS = [
    (D("0.00"), D("0.026"), D("0.00")),
    (D("12000.00"), D("0.0125"), D("312.00")),
    (D("48000.00"), D("0.01"), D("762.00")),
]


def _schedule() -> BracketSchedule:
    return SOURCE.get(FAMILY, 2025, BRACKETS).values


def test_2025_brackets_are_the_three_columns_as_printed() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS
    assert data.values.up_to is None


def test_2025_brackets_have_no_rounding_rule_and_cite_the_form() -> None:
    data = SOURCE.get(FAMILY, 2025, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING
    assert data.sources == (CRA_FORM_TEXT,)


def test_2025_brackets_have_no_upper_boundary() -> None:
    schedule = _schedule()

    assert schedule.up_to is None
    assert not schedule.has_range


@pytest.mark.parametrize("amount", ["0.00", "48000.00", "48000.01", "500000.00", "99999999.99"])
def test_the_table_covers_every_amount(amount: str) -> None:
    assert _schedule().covers(D(amount))


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("12000.00", "0.00"),
        ("12000.01", "12000.00"),
        ("48000.00", "12000.00"),
        ("48000.01", "48000.00"),
        ("500000.00", "48000.00"),
    ],
)
def test_a_line_5_at_a_bound_is_in_the_lower_column(amount: str, lower: str) -> None:
    assert _schedule().column_for(D(amount)).lower == D(lower)


def test_each_printed_constant_is_the_unrounded_tax_of_the_columns_below_it_to_the_cent() -> None:
    # The form's own check (never used to compute): the printed line 11 of each column equals the
    # exact credit of the full columns below it, rounded once to the cent (312.00 = 12,000.00 x
    # 2.6%; 762.00 = 312.00 + 36,000.00 x 1.25%, both exact).
    brackets = _schedule().brackets
    owed = D(0)
    for below, bracket in zip(brackets, brackets[1:], strict=False):
        owed += (bracket.lower - below.lower) * below.rate
        assert owed.quantize(D("0.01"), rounding=ROUND_HALF_UP) == bracket.tax_at_start
