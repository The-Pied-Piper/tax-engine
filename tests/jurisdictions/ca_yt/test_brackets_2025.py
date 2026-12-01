"""2025 `ca-yt/brackets`, checked against Form YT428 (CRA 5011-C, 2025), Part A.

Form text (confirmed 2026-12-01 from the text version, CRA_FORM_TEXT below, compared with the PDF;
they differ on one figure, column 4's line 3, where the PDF prints 177,882.00 and the text says
117,882.00, so the PDF wins): "Column 1: Line 1 is $57,375 or less", "Line 3: 0.00", "Line 5: Rate
6.4%", "Line 7: 0.00"; "Column 2: Line 1 is more than $57,375 but not more than $114,750", "Line
3: 57,375.00", "9%", "3,672.00"; "Column 3: Line 1 is more than $114,750 but not more than
$177,882", "114,750.00", "10.9%", "8,835.75"; "Column 4: Line 1 is more than $177,882 but not
more than $500,000", "177,882.00", "12.8%", "15,717.14"; "Column 5: Line 1 is more than $500,000",
"500,000.00", "15%", "56,948.24".

Each bracket holds the form's column: its lower bound (line 3), its rate (line 5) and the printed
tax at its start (line 7), carried as printed. The dataset has no rounding rule. Column 5 has no
upper boundary, so the schedule has no `up_to` and covers every amount.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.domain.parameters.brackets import BRACKETS, BracketSchedule
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_yt.yt428_support import COLUMNS, parameter_source

D = Decimal
FAMILY = "ca-yt/brackets"
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5011-c/5011-c-25e.txt"


def _schedule() -> BracketSchedule:
    return parameter_source().get(FAMILY, 2025, BRACKETS).values


def test_2025_brackets_are_the_five_columns_as_printed() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
        (D("0.00"), D("0.064"), D("0.00")),
        (D("57375.00"), D("0.09"), D("3672.00")),
        (D("114750.00"), D("0.109"), D("8835.75")),
        (D("177882.00"), D("0.128"), D("15717.14")),
        (D("500000.00"), D("0.15"), D("56948.24")),
    ]
    assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == COLUMNS


def test_2025_brackets_have_no_rounding_rule() -> None:
    data = parameter_source().get(FAMILY, 2025, BRACKETS)

    assert data.rounding == NO_ROUNDING
    assert data.values.tax_at_start_rounding == NO_ROUNDING


def test_2025_brackets_cite_form_yt428() -> None:
    assert parameter_source().get(FAMILY, 2025, BRACKETS).sources == (CRA_FORM_TEXT,)


def test_2025_brackets_have_no_upper_boundary() -> None:
    schedule = _schedule()

    assert schedule.up_to is None
    assert not schedule.has_range


@pytest.mark.parametrize("amount", ["0.00", "500000.00", "500000.01", "99999999.99"])
def test_the_table_covers_every_amount(amount: str) -> None:
    assert _schedule().covers(D(amount))


@pytest.mark.parametrize(
    ("amount", "lower"),
    [
        ("0.00", "0.00"),
        ("57375.00", "0.00"),
        ("57375.01", "57375.00"),
        ("114750.00", "57375.00"),
        ("114750.01", "114750.00"),
        ("177882.00", "114750.00"),
        ("177882.01", "177882.00"),
        ("500000.00", "177882.00"),
        ("500000.01", "500000.00"),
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
