"""Form T2222 (2025) line 12: "Enter your net income from line 23600 of your return multiplied by
20%".

Two steps: a `core/record_total` copy of the T1 net income (`ca/t1_taxable_income.net_income`) and
`core/apply_rate` over the `ca/northern_residency_rate` dataset. The form is composed by
`tests/t2222_support.py` with the T1 forms and Schedule 8.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.t2222_support import days, figure, steps, t2222, worksheets

D = Decimal

# salary: (net income, line 12).
TABLE = [
    ("20000", "19835.00", "3967.00"),
    ("30000", "29735.00", "5947.00"),
    ("70000", "69335.00", "13867.00"),
    ("200000", "198926.00", "39785.20"),
]


def test_line_12_copies_the_t1_net_income_then_takes_20_percent() -> None:
    copy, rate = steps("t2222_line_12.yaml")

    assert copy == {
        "name": "core/record_total",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_taxable_income.net_income"},
        "produces": {"output": "ca/t2222_net_income_line_23600"},
    }
    assert rate == {
        "name": "core/apply_rate",
        "reference": "12",
        "unit": "ca/cad",
        "params": {"rate": "ca/northern_residency_rate"},
        "consumes": {"base": "ca/t2222_net_income_line_23600"},
        "produces": {"output": "ca/t2222_line_12"},
    }


@pytest.mark.parametrize(("salary", "net_income", "line_12"), TABLE)
def test_line_12_is_20_percent_of_the_t1_net_income(
    tmp_path: Path, salary: str, net_income: str, line_12: str
) -> None:
    sheet = t2222(worksheets(tmp_path, salary, *days(365, 365)))

    assert figure(sheet, "ca/t2222_net_income_line_23600") == D(net_income)
    assert figure(sheet, "ca/t2222_line_12") == D(line_12)
