"""NT479 (2025) line 14, the basic supplement for self, a printed figure.

Form text (Form NT479, CRA 5012-TC): "Line 14: Basic supplement for self 350.00". One
core/credit_amount step claiming the `ca-nt/cost_of_living_supplement_self` dataset figure; the
filer gives nothing, so it is 350.00 at every salary.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize("salary", ["3500", "70000"])
def test_line_14_is_the_printed_350(tmp_path: Path, salary: str) -> None:
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_14)

    assert value == D("350.00")
    assert str(value) == "350.00"


def test_line_14_is_one_credit_amount_step_on_the_supplement_dataset() -> None:
    (step,) = s.steps(reference="14")

    s.assert_step(
        step,
        name="core/credit_amount",
        unit="ca/cad",
        params={"amount": s.SUPPLEMENT_SELF},
        produces={"output": s.LINE_14},
    )
