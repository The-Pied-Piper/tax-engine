"""A $70,000 Ontario run with unused tuition and education amounts: Schedule ON(S11) through ON428.

Form text (Schedule ON(S11), CRA 5006-s11-25e): line 5 "Enter whichever is less: amount from line 1
or line 4. Enter this amount on line 58560 of your Form ON428."; (Form ON428, CRA 5006-c-25e) "Line
33 and line 58560: Your unused tuition and education amounts (attach Schedule ON(S11))" and "Line
35: Add lines 31 to 34.". At $70,000 the taxable income (69,335.00) is over $52,886, so S11 line 2
is ON428 line 8 (4,175.82) divided by 5.05% = 82,689.50, and line 4 is that less line 31
(17,116.23) = 65,573.27. A claim of 3,000.00 takes 3,000.00 x 5.05% = 151.50 off the Ontario tax
(3,911.45 to 3,759.95); a claim of 90,000.00 is held to line 4.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.kinds import bundled_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")


@pytest.mark.parametrize(
    ("line_1", "line_5", "line_8", "line_35", "ontario_tax"),
    [
        # Left at 0: nothing claimed, line 35 is line 31 alone.
        ("0", "0", "0.00", "17116.23", "3911.45"),
        ("3000", "3000", "0.00", "20116.23", "3759.95"),
        # Over line 4: the claim is line 4 and the rest is carried forward.
        ("90000", "65573.27", "24426.73", "82689.50", "600.00"),
    ],
)
def test_the_claim_reaches_on428_line_33_and_line_35(
    line_1: str, line_5: str, line_8: str, line_35: str, ontario_tax: str
) -> None:
    kinds = bundled_kinds()
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            ONTARIO,
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D("70000")),
                Artifact(kinds.kind("ca-on/on_s11_unused_amounts_line_1"), D(line_1)),
            ),
        )
    )
    (s11,) = worksheets["ca-on/on_s11"]
    (on428_tax,) = worksheets["ca-on/on428_tax"]

    assert s11.get(kinds.kind("ca-on/on_s11_income_base_line_2")).value == D("82689.50")
    assert s11.get(kinds.kind("ca-on/on_s11_income_base_less_credits_line_4")).value == D(
        "65573.27"
    )
    assert s11.get(kinds.kind("ca-on/on_s11_amount_claimed_line_5")).value == D(line_5)
    assert s11.get(kinds.kind("ca-on/on_s11_carry_forward_line_8")).value == D(line_8)
    assert on428_tax.get(kinds.kind("ca-on/on428_unused_tuition_line_33")).value == D(line_5)
    assert on428_tax.get(kinds.kind("ca-on/on428_credits_with_transfers_line_35")).value == D(
        line_35
    )
    assert on428_tax.get(kinds.kind("ca-on/on428_ontario_tax_line_90")).value == D(ontario_tax)
