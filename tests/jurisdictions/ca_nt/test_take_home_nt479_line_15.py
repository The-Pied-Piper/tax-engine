"""NT479 (2025) line 15, the supplement for a spouse or common-law partner.

Form text (Form NT479, CRA 5012-TC): "Line 15 and line 62470: If you had a spouse or common-law
partner on December 31, 2025, enter $350. If not, enter "0"." The answer is an optional yes/no
count (`ca-nt/nt479_spouse_or_common_law_partner_line_15`, blank read as 0, a count above 1
refused by ca/yes_or_no_count); the printed 350 is the `ca-nt/cost_of_living_supplement_spouse`
dataset, claimed through core/credit_amount; core/times_count multiplies the claim by the checked
answer, as NL428 line 40 does. A single filer leaves the answer blank, so line 15 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.errors import InputAboveBoundError
from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(("line_15", "expected"), [(None, "0.00"), (0, "0.00"), (1, "350.00")])
def test_line_15_is_the_printed_350_when_the_answer_is_1_and_0_otherwise(
    tmp_path: Path, line_15: int | None, expected: str
) -> None:
    value = s.figure(s.sheet(tmp_path, "10000", line_15=line_15), s.LINE_15)

    assert value == D(expected)
    assert str(value) == expected


def test_an_answer_of_2_is_rejected_so_the_amount_cannot_be_doubled(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        s.sheet(tmp_path, "10000", line_15=2)


def test_line_15_is_the_checked_answer_times_the_dataset_claim() -> None:
    (check,) = [
        step
        for step in s.steps(name="ca/yes_or_no_count")
        if step["consumes"] == {"count": s.LINE_15_INPUT}
    ]
    (claim,) = [
        step
        for step in s.steps(name="core/credit_amount")
        if step["params"] == {"amount": s.SUPPLEMENT_SPOUSE}
    ]
    (times,) = s.steps(reference="15")

    s.assert_step(check, consumes={"count": s.LINE_15_INPUT}, blank={"count": "0"})
    s.assert_step(claim, unit="ca/cad")
    s.assert_step(
        times,
        name="core/times_count",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"amount": claim["produces"]["output"], "count": check["produces"]["output"]},
        produces={"output": s.LINE_15},
    )
