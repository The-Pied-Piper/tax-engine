"""NU479 (2025) line 10, the base amount of the cost of living supplement.

Form text (Form NU479, CRA 5014-TC): "Line 10: Base amount $60,000.00". A printed figure, claimed
whole through core/credit_amount from the `ca-nu/cost_of_living_supplement_base_amount` dataset.
Line 9 copies line 5 and has no step.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from tests.jurisdictions.ca_nu import nu479_support as s

D = Decimal


def test_line_10_is_the_printed_60000_whatever_the_salary(tmp_path: Path) -> None:
    for salary in ("20000", "80000"):
        value = s.figure(s.sheet(tmp_path / salary, salary, exports=s.SUPPLEMENT_LINES), s.LINE_10)

        assert value == D("60000.00")
        assert str(value) == "60000.00"


def test_line_10_is_one_credit_amount_step_over_the_base_amount_dataset() -> None:
    (step,) = s.steps(reference="10")

    assert step == {
        "name": "core/credit_amount",
        "title": "Base amount",
        "reference": "10",
        "unit": "ca/cad",
        "params": {"amount": s.SUPPLEMENT_BASE},
        "produces": {"output": s.LINE_10},
    }
