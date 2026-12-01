"""2025 `ca-nt/brackets`, checked against Form NT428 (CRA 5012-C, 2025), Part A.

Form text (confirmed 2026-12-01 from the text version, CRA_FORM_TEXT below; the PDF agrees on every
figure): "Column 1: Line 1 is $51,964 or less", "Line 3: 0.00", "Line 5: Rate 5.9%", "Line 7: 0.00";
"Column 2: Line 1 is more than $51,964 but not more than $103,930", "Line 3: 51,964.00", "7%",
"3,065.88"; "Column 3: Line 1 is more than $103,930 but not more than $168,967", "103,930.00", "9%",
"7,534.95"; "Column 4: Line 1 is more than $168,967", "168,967.00", "14.05%", "15,469.47".

Each bracket holds the form's column: its lower bound (line 3), its rate (line 5) and the printed
tax at its start (line 7), carried as printed. The dataset has no rounding rule. Column 4 has no
upper boundary, so the schedule has no `up_to` and covers every amount.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.domain.parameters.brackets import BRACKETS, BracketSchedule
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_nt.nt428_support import COLUMNS, parameter_source

D = Decimal
FAMILY = "ca-nt/brackets"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5012-c/5012-c-25e.txt"


def _schedule() -> BracketSchedule:
    return parameter_source().get(FAMILY, 2025, BRACKETS).values


def test_2025_brackets_are_the_four_columns_as_printed() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.059"), D("0.00")),
        (D("51964.00"), D("0.086"), D("3065.88")),
        (D("103930.00"), D("0.122"), D("7534.95")),
        (D("168967.00"), D("0.1405"), D("15469.47")),
    ]
    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS


def test_2025_brackets_have_no_rounding_rule() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


def test_2025_brackets_cite_form_nt428() -> None:
    assert parameter_source().get(FAMILY, 2025, BRACKETS).sources == (CRA_FORM_TEXT,)


def test_2025_brackets_have_no_upper_boundary() -> None:
    schedule = _schedule()

    assert schedule.up_to is None
    assert not schedule.has_range


@pytest.mark.parametrize("amount", ["0.00", "168967.00", "168967.01", "500000.00", "99999999.99"])
def test_the_table_covers_every_amount(amount: str) -> None:
    assert _schedule().covers(D(amount))


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("51964.00", "0.00"),
        ("51964.01", "51964.00"),
        ("103930.00", "51964.00"),
        ("103930.01", "103930.00"),
        ("168967.00", "103930.00"),
        ("168967.01", "168967.00"),
        ("500000.00", "168967.00"),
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
