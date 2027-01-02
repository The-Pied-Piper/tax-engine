"""NT479 (2025) line 18, the basic credit of the spouse or common-law partner.

Form text (Form NT479, CRA 5012-TC): "Line 18 and line 62480: If you had a spouse or common-law
partner on December 31, 2025, enter the basic credit for self from their Form NT479. If not, enter
"0"." Their basic credit is lines 7 to 13 of the form over their net income (Schedule 5 line 4,
blank read as 0, floored at 0). By hand: 5,000 x 2.6% = 130.00; 50,000 is in column 3, 2,000 x 1%
+ 762.00 = 782.00; 100,000 gives 1,282.00, capped at 942.00. A partner's amounts on lines 24400,
25000 or 25600 can only lower that figure, so a typed line 18 (blank takes the computed one) is
used when at most the computed figure and refused above it (ca/given_or_maximum).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("spouse", "partner_net_income", "entered", "expected"),
    [
        (None, None, None, "0.00"),
        (0, "5000", None, "0.00"),
        (1, "0", None, "0.00"),
        (1, "-5000", None, "0.00"),
        (1, "5000", None, "130.00"),
        (1, "50000", None, "782.00"),
        (1, "100000", None, "942.00"),
        (1, "5000", "0", "0.00"),
        (1, "5000", "100", "100.00"),
        (1, "5000", "130", "130.00"),
    ],
)
def test_line_18_is_the_partner_basic_credit_or_a_lower_entered_figure(
    tmp_path: Path,
    spouse: int | None,
    partner_net_income: str | None,
    entered: str | None,
    expected: str,
) -> None:
    result = s.sheet(
        tmp_path,
        "10000",
        spouse=spouse,
        partner_net_income=partner_net_income,
        line_18=entered,
    )
    value = s.figure(result, s.LINE_18)

    assert value == D(expected)
    assert str(value) == expected


def test_an_entered_figure_above_the_computed_one_is_refused(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        s.sheet(tmp_path, "10000", spouse=1, partner_net_income="5000", line_18="130.01")


def test_line_18_is_worked_from_schedule_5_by_the_filers_own_table_and_gated() -> None:
    (net_income,) = [
        step
        for step in s.steps(name="core/record_total")
        if step["consumes"] == {"records": s.PARTNER_NET_INCOME_RECORDS}
    ]
    (count,) = s.steps(name="core/multiply_counts")
    (entered,) = [
        step
        for step in s.steps(name="core/times_count")
        if step["consumes"]["amount"] == s.LINE_18_INPUT
    ]
    (maximum,) = [
        step
        for step in s.steps(name="core/capped_amount")
        if step["produces"]["output"] == s.PARTNER_BASIC_CREDIT
    ]
    (gated,) = [
        step
        for step in s.steps(name="core/times_count")
        if step["consumes"]["amount"] == s.PARTNER_BASIC_CREDIT
    ]
    (line,) = s.steps(reference="18")

    s.assert_step(net_income, blank={"records": {"ca/spouse_net_income_line_4_if_spouse": "0"}})
    # The filer's column and the partner's, from the one table.
    for name in (
        "core/bracket_column_lower_bound",
        "core/bracket_column_rate",
        "core/bracket_column_tax_at_start",
    ):
        assert [step["params"] for step in s.steps(name=name)] == [{"schedule": s.BRACKETS}] * 2
    s.assert_step(
        entered,
        consumes={"amount": s.LINE_18_INPUT, "count": count["produces"]["output"]},
        blank={"amount": "pass_on"},
    )
    s.assert_step(
        gated,
        consumes={
            "amount": maximum["produces"]["output"],
            "count": count["produces"]["output"],
        },
    )
    assert line == {
        "name": "ca/given_or_maximum",
        "title": "Basic credit for self from the spouse's Form NT479",
        "reference": "18",
        "unit": "ca/cad",
        "consumes": {
            "given": entered["produces"]["output"],
            "maximum": gated["produces"]["output"],
        },
        "blank": {"given": "compute"},
        "produces": {"output": s.LINE_18},
    }


@pytest.mark.parametrize("spouse", [None, 0])
def test_an_entered_figure_with_no_partner_gives_0(tmp_path: Path, spouse: int | None) -> None:
    result = s.sheet(tmp_path, "10000", spouse=spouse, line_18="258.31")

    assert str(s.figure(result, s.LINE_18)) == "0.00"
