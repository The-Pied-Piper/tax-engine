"""NT479 (2025) line 15, the supplement for a spouse or common-law partner.

Form text (Form NT479, CRA 5012-TC): "Line 15 and line 62470: If you had a spouse or common-law
partner on December 31, 2025, enter $350. If not, enter "0"." The answer is the T1's, shared with
every form that asks it: core/first_record_count reads its checked value (0 when left out), the
printed 350 is the `ca-nt/cost_of_living_supplement_spouse` dataset, claimed through
core/credit_amount, and core/times_count multiplies the claim by the count.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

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


def test_line_15_is_the_shared_partner_answer_times_the_dataset_claim() -> None:
    (count,) = [
        step
        for step in s.steps(name="core/first_record_count")
        if step["consumes"] == {"records": s.PARTNER_CHECKED}
    ]
    (claim,) = [
        step
        for step in s.steps(name="core/credit_amount")
        if step["params"] == {"amount": s.SUPPLEMENT_SPOUSE}
    ]
    (times,) = s.steps(reference="15")

    s.assert_step(claim, unit="ca/cad")
    s.assert_step(
        times,
        name="core/times_count",
        unit="ca/cad",
        params={"rounding": s.CENT_ROUNDING},
        consumes={"amount": claim["produces"]["output"], "count": count["produces"]["output"]},
        produces={"output": s.LINE_15},
    )
