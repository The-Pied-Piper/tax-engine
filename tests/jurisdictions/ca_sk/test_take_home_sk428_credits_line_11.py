"""SK428 (2025) line 11, the base of the spouse or common-law partner amount.

Form text (Form SK428, CRA 5008-c-25e.txt): "Line 11: Base amount 21,440.00". The figure is the
`ca-sk/spouse_amount_base` dataset, claimed whole through core/credit_amount, so it is the same at
every salary.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tests.jurisdictions.ca_sk import sk428_credits_support as s

D = Decimal
LINES = ("sk428_credits_line_11.yaml",)
BASE = "ca-sk/spouse_amount_base"


@pytest.mark.parametrize("salary", ["0", "70000", "200000"])
def test_line_11_is_the_printed_base_at_every_salary(tmp_path: Path, salary: str) -> None:
    assert s.value(s.sheet(tmp_path, salary, LINES, (BASE,)), BASE) == D("21440.00")
