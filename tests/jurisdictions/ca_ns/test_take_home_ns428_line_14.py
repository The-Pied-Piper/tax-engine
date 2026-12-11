"""NS428 (2025) line 14, the base of the amount for an eligible dependant.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 14: Base amount 12,618.00". The figure is
the `ca-ns/eligible_dependant_amount_base` dataset, claimed whole through core/credit_amount, so it
is the same at every salary.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tests.jurisdictions.ca_ns import ns428_credits_support as s

D = Decimal
IDENTIFIER = "ca-ns/eligible_dependant_amount_base"
NEEDS = ("ns428_line_14.yaml",)


@pytest.mark.parametrize("salary", ["20000", "70000"])
def test_line_14_is_the_printed_base_at_every_salary(tmp_path: Path, salary: str) -> None:
    sheet = s.sheet(tmp_path, salary, NEEDS, (IDENTIFIER,))

    assert s.value(sheet, IDENTIFIER) == D("12618.00")
    assert s.kind(IDENTIFIER) is ns_catalog.ELIGIBLE_DEPENDANT_AMOUNT_BASE
