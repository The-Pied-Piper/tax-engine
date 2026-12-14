"""The amounts transferred from a spouse or common-law partner (ON428 line 34, Schedule ON(S2))
end to end.

Ontario, 2025, the real manifest. Schedule ON(S2) takes the figures from the spouse's own Form
ON428 as inputs and works out line 11 (see `test_on428_s2.py`); ON428 line 34 copies it and line 35
adds it to lines 31 and 32, which feeds the credit at 5.05% on line 44 and so the Ontario tax.

Hand-computed with the lower-income spouse of `test_on428_s2.py`: S2 line 11 is 3,186.10. At a
$70,000 salary line 35 is 17,116.23 without a transfer and 17,116.23 + 3,186.10 = 20,302.33 with
it; the extra credit is 3,186.10 x 5.05% = 160.90, so line 90 falls from 3,911.45 to 3,750.55 and
the total payable from 11,497.09 to 11,336.19. A $300,000 salary pays the Ontario surtax on that
tax (20% and 36%), so the same 160.90 takes 160.90 x 1.56 = 251.00 off the total payable, from
115,125.68 to 114,874.68.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
SPOUSE = {
    "on428_s2_age_amount_line_1": "1234.50",
    "on428_s2_pension_income_amount_line_2": "1500.25",
    "on428_s2_disability_amount_line_3": "2000.75",
    "on428_s2_spouse_taxable_income_line_5_input": "4000.00",
    "on428_s2_line_6_input": "1200.10",
    "on428_s2_line_7_input": "800.20",
    "on428_s2_line_8_input": "450.30",
}


def _sheets(salary: str, spouse: bool) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if spouse:
        given += [Artifact(kinds.kind(f"ca-on/{name}"), D(value)) for name, value in SPOUSE.items()]
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


@pytest.mark.parametrize(
    ("salary", "spouse", "line_34", "line_35", "line_90", "total_payable"),
    [
        ("70000", False, "0.00", "17116.23", "3911.45", "11497.09"),
        ("70000", True, "3186.10", "20302.33", "3750.55", "11336.19"),
        ("300000", False, "0.00", "17180.58", "44671.04", "115125.68"),
        ("300000", True, "3186.10", "20366.68", "44420.04", "114874.68"),
    ],
)
def test_the_transfer_reaches_line_35_the_ontario_tax_and_the_total_payable(
    salary: str,
    spouse: bool,
    line_34: str,
    line_35: str,
    line_90: str,
    total_payable: str,
) -> None:
    kinds = artifact_kinds()
    sheets = _sheets(salary, spouse)
    (on428_tax,) = sheets["ca-on/on428_tax"]
    (t1,) = sheets["ca/t1_tax_and_credits"]

    assert on428_tax.get(
        kinds.kind("ca-on/on428_amounts_transferred_from_spouse_line_34")
    ).value == D(line_34)
    assert on428_tax.get(kinds.kind("ca-on/on428_credits_with_transfers_line_35")).value == D(
        line_35
    )
    assert on428_tax.get(kinds.kind("ca-on/on428_ontario_tax_line_90")).value == D(line_90)
    assert t1.get(kinds.kind("ca/total_payable")).value == D(total_payable)
