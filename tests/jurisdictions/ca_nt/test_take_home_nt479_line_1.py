"""NT479 (2025) line 1, the amount from line 23600 of the return, from the salary alone.

Form text (Form NT479, CRA 5012-TC): "Line 1: Amount from line 23600 of your return". The T1
taxable income form exports line 23600 (`ca/net_income`) and another form reads an export only as a
record list, so the one step is core/record_total over those records, as NT428 line 1 is. Expected
figures: the salary less the enhanced CPP deduction (T1 line 22215), 20,000 gives 19,835.00 and
70,000 gives 69,335.00 (1% of 66,500 = 665.00).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal


@pytest.mark.parametrize(("salary", "expected"), [("20000", "19835.00"), ("70000", "69335.00")])
def test_line_1_is_the_t1_net_income(tmp_path: Path, salary: str, expected: str) -> None:
    assert s.net_income(D(salary)) == D(expected)
    value = s.figure(s.sheet(tmp_path, salary), s.LINE_1)

    assert value == D(expected)
    assert isinstance(value, Decimal)


def test_line_1_is_one_record_total_over_the_t1_net_income_export() -> None:
    (step,) = s.steps(reference="1")

    assert step["name"] == "core/record_total"
    assert step["unit"] == "ca/cad"
    assert step["consumes"] == {"records": "ca/t1_taxable_income.net_income"}
    assert step["produces"] == {"output": s.LINE_1}
