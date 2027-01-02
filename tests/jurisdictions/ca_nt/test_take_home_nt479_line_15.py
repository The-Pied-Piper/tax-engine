"""NT479 (2025) line 15, the supplement for a spouse or common-law partner.

Form text (Form NT479, CRA 5012-TC): "Line 15 and line 62470: If you had a spouse or common-law
partner on December 31, 2025, enter $350. If not, enter "0"." The T1's answer, shared with every
form that asks it (0 when left out), is also yes for a partner who died during the year, so it is
multiplied (core/multiply_counts) by the optional line 15 answer (blank read as 1, above 1 refused).
The printed 350 is the `ca-nt/cost_of_living_supplement_spouse` dataset, claimed through
core/credit_amount, and core/times_count multiplies the claim by the product.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(
    ("spouse", "partner_net_income", "expected"),
    [(None, None, "0.00"), (0, None, "0.00"), (1, "0", "350.00")],
)
def test_line_15_is_the_printed_350_with_a_spouse_and_0_otherwise(
    tmp_path: Path, spouse: int | None, partner_net_income: str | None, expected: str
) -> None:
    result = s.sheet(tmp_path, "10000", spouse=spouse, partner_net_income=partner_net_income)
    value = s.figure(result, s.LINE_15)

    assert value == D(expected)
    assert str(value) == expected


@pytest.mark.parametrize(
    ("spouse", "line_15", "expected"),
    [(1, None, "350.00"), (1, 1, "350.00"), (1, 0, "0.00"), (0, 1, "0.00")],
)
def test_the_line_15_answer_can_say_there_was_no_partner_on_december_31(
    tmp_path: Path, spouse: int, line_15: int | None, expected: str
) -> None:
    result = s.sheet(tmp_path, "10000", spouse=spouse, partner_net_income="5000", line_15=line_15)

    assert str(s.figure(result, s.LINE_15)) == expected


def test_a_line_15_answer_of_0_makes_line_18_0(tmp_path: Path) -> None:
    result = s.sheet(tmp_path, "10000", spouse=1, partner_net_income="5000", line_15=0)

    assert str(s.figure(result, s.LINE_18)) == "0.00"


def test_an_answer_of_2_is_rejected_so_the_amount_cannot_be_doubled(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        s.sheet(tmp_path, "10000", spouse=1, partner_net_income="0", line_15=2)


def test_line_15_is_both_partner_answers_times_the_dataset_claim() -> None:
    (count,) = [
        step
        for step in s.steps(name="core/first_record_count")
        if step["consumes"] == {"records": s.PARTNER_CHECKED}
    ]
    (check,) = [
        step
        for step in s.steps(name="ca/yes_or_no_count")
        if step["consumes"] == {"count": s.LINE_15_INPUT}
    ]
    (both,) = s.steps(name="core/multiply_counts")
    (claim,) = [
        step
        for step in s.steps(name="core/credit_amount")
        if step["params"] == {"amount": s.SUPPLEMENT_SPOUSE}
    ]
    (times,) = s.steps(reference="15")

    s.assert_step(check, blank={"count": "1"})
    s.assert_step(
        both,
        consumes={"counts": [count["produces"]["output"], check["produces"]["output"]]},
    )
    s.assert_step(claim, unit="ca/cad")
    s.assert_step(
        times,
        name="core/times_count",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"amount": claim["produces"]["output"], "count": both["produces"]["output"]},
        produces={"output": s.LINE_15},
    )
