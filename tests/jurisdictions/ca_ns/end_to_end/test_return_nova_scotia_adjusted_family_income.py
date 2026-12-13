"""The Nova Scotia adjusted family income (NS428 lines 65 to 70, both columns) end to end.

Nova Scotia, 2025, the real manifest. Form NS428 (CRA 5003-C, 5003-c-25e.txt): lines 65 to 69 each
have "Column 1 You" and "Column 2 Your spouse or common-law partner", "Line 70: Add the amounts
from line 69 of columns 1 and 2", and line 81 is "Line 79 minus line 80" where line 79 is the
amount from line 70 and line 80 is the base amount 15,000.00.

Hand-computed at a salary of 20,000 with a partner net income of 5,000.00 (Schedule 5 line 4,
asked once), a partner UCCB repayment of 100.00, RDSP income repayment of 50.00, UCCB income of
400.00 and RDSP income of 250.25. Column 1 is 19,835.00 (the salary less the CPP deduction of
165.00). Column 2: line 65 is 5,000.00, line 66 is 150.00, line 67 is 5,150.00, line 68 is 650.25
and line 69 is 4,499.75. Line 70 is 19,835.00 + 4,499.75 = 24,334.75 and line 81 is 24,334.75 less
15,000.00 = 9,334.75 (4,835.00 without the partner).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal


def _figures(given: dict[str, str]) -> tuple[Decimal, Decimal]:
    kinds = artifact_kinds()
    typed = (
        Artifact(EMPLOYMENT_INCOME, D("20000")),
        *(
            Artifact(kinds.kind(name), kinds.kind(name).value_type(amount))
            for name, amount in given.items()
        ),
    )
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-NS"), 2025, typed)
    )
    (ns428,) = sheets["ca-ns/ns428"]

    def figure(identifier: str) -> Decimal:
        return D(ns428.get(kinds.kind(identifier)).value)

    return (
        figure("ca-ns/ns428_adjusted_family_income_line_70"),
        figure("ca-ns/ns428_line_81"),
    )


@pytest.mark.parametrize(
    ("given", "line_70", "line_81"),
    [
        (
            {
                "ca/spouse_net_income_line_4": "5000.00",
                "ca/spouse_or_common_law_partner_on_december_31": "1",
                "ca-ns/ns428_uccb_repayment_line_21300_column_2": "100.00",
                "ca-ns/ns428_rdsp_income_repayment_line_23200_column_2": "50.00",
                "ca-ns/ns428_uccb_income_line_11700_column_2": "400.00",
                "ca-ns/ns428_rdsp_income_line_12500_column_2": "250.25",
            },
            "24334.75",
            "9334.75",
        ),
        ({}, "19835.00", "4835.00"),
    ],
)
def test_the_partner_column_reaches_line_70_and_line_81(
    given: dict[str, str], line_70: str, line_81: str
) -> None:
    assert _figures(given) == (D(line_70), D(line_81))
