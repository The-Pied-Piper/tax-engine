"""2025 `ca-nu/brackets`, checked against Form NU428 (CRA 5014-C, 2025), Part A.

Form text (confirmed 2026-12-01 from the text version, CRA_FORM_TEXT below; the PDF agrees on every
figure): "Column 1: Line 1 is $54,707 or less", "Line 3: 0.00", "Line 5: Rate 4%", "Line 7: 0.00";
"Column 2: Line 1 is more than $54,707 but not more than $109,413", "Line 3: 54,707.00", "7%",
"2,188.28"; "Column 3: Line 1 is more than $109,413 but not more than $177,881", "109,413.00", "9%",
"6,017.70"; "Column 4: Line 1 is more than $177,881", "177,881.00", "11.5%", "12,179.82".

Each bracket holds the form's column: its lower bound (line 3), its rate (line 5) and the printed
tax at its start (line 7), carried as printed. The dataset has no rounding rule. Column 4 has no
upper boundary, so the schedule has no `up_to` and covers every amount.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.domain.parameters.brackets import BRACKETS, BracketSchedule
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_nu.nu428_support import COLUMNS, parameter_source

D = Decimal
FAMILY = "ca-nu/brackets"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-c/5014-c-25e.txt"


def _schedule() -> BracketSchedule:
    return parameter_source().get(FAMILY, 2025, BRACKETS).values


def test_2025_brackets_are_the_four_columns_as_printed() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.04"), D("0.00")),
        (D("54707.00"), D("0.07"), D("2188.28")),
        (D("109413.00"), D("0.09"), D("6017.70")),
        (D("177881.00"), D("0.115"), D("12179.82")),
    ]
    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS


def test_2025_brackets_have_no_rounding_rule() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


def test_2025_brackets_cite_form_nu428() -> None:
    assert parameter_source().get(FAMILY, 2025, BRACKETS).sources == (CRA_FORM_TEXT,)


def test_2025_brackets_have_no_upper_boundary() -> None:
    schedule = _schedule()

    assert schedule.up_to is None
    assert not schedule.has_range


@pytest.mark.parametrize("amount", ["0.00", "177881.00", "177881.01", "500000.00", "99999999.99"])
def test_the_table_covers_every_amount(amount: str) -> None:
    assert _schedule().covers(D(amount))


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("54707.00", "0.00"),
        ("54707.01", "54707.00"),
        ("109413.00", "54707.00"),
        ("109413.01", "109413.00"),
        ("177881.00", "109413.00"),
        ("177881.01", "177881.00"),
        ("500000.00", "177881.00"),
    ],
)
def test_the_column_is_the_one_the_form_prints_for_the_amount(amount: str, lower: str) -> None:
    assert _schedule().column_for(D(amount)).lower == D(lower)


def test_each_printed_constant_is_the_unrounded_tax_of_the_columns_below_it_to_the_cent() -> None:
    # The form's own check (never used to compute): the printed line 7 of each column equals the
    # exact tax of the full columns below it, rounded once to the cent.
    brackets = _schedule().brackets
    owed = D(0)
    for below, bracket in zip(brackets, brackets[1:], strict=False):
        owed += (bracket.lower - below.lower) * below.rate
        assert owed.quantize(D("0.01"), rounding=ROUND_HALF_UP) == bracket.tax_at_start
