"""The Prince Edward Island adjusted family income (PE428 lines 68 to 73, both columns) end to end.

Prince Edward Island, 2025, the real manifest. Form PE428 (CRA 5002-C, 5002-c-25e.txt): lines 68 to
72 each have "Column 1 You" and "Column 2 Your spouse or common-law partner", "Line 73: Add the
amounts from line 72 of columns 1 and 2", line 82 is the amount from line 73, line 83 is the base
amount 22,650.00, line 84 is line 82 minus line 83, line 86 is 5% of it, line 81 adds lines 75 to 80
(350 + the 350 spouse reduction of line 77) and line 87 is line 81 minus line 86.

Hand-computed at a salary of 28,000 with a partner net income of 8,000.00 (Schedule 5 line 4, asked
once) and the spouse reduction of line 77 claimed as 350. Column 1 is 27,755.00 (the salary less the
CPP deduction of 245.00). Column 2: line 68 is 8,000.00, line 70 is 8,000.00 and line 72 is
8,000.00.
Line 73 is 27,755.00 + 8,000.00 = 35,755.00, line 84 is 35,755.00 - 22,650.00 = 13,105.00 (5,105.00
without the partner), line 86 is 5% x 13,105.00 = 655.25 (255.25), line 81 is 700.00 and line 87 is
44.75 (444.75 without the partner).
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
LINE_77 = "ca-pe/pe428_reduction_for_spouse_or_common_law_partner_line_77"


def _figures(given: dict[str, str]) -> tuple[Decimal, ...]:
    kinds = artifact_kinds()
    typed = (
        Artifact(EMPLOYMENT_INCOME, D("28000")),
        *(
            Artifact(kinds.kind(name), kinds.kind(name).value_type(amount))
            for name, amount in given.items()
        ),
    )
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, typed)
    )
    (pe428,) = sheets["ca-pe/pe428"]
    return tuple(
        D(pe428.get(kinds.kind(f"ca-pe/{name}")).value)
        for name in (
            "pe428_adjusted_family_income_line_73",
            "pe428_income_over_base_amount_line_84",
            "pe428_low_income_tax_reduction_line_87",
        )
    )


@pytest.mark.parametrize(
    ("given", "line_73", "line_84", "line_87"),
    [
        (
            {
                "ca/spouse_net_income_line_4": "8000.00",
                "ca/spouse_or_common_law_partner_on_december_31": "1",
                LINE_77: "350.00",
            },
            "35755.00",
            "13105.00",
            "44.75",
        ),
        (
            {
                "ca/spouse_net_income_line_4": "8000.00",
                "ca/spouse_or_common_law_partner_on_december_31": "1",
                LINE_77: "350.00",
                "ca-pe/pe428_uccb_repayment_line_69_column_2": "100.00",
                "ca-pe/pe428_uccb_income_line_71_column_2": "300.00",
            },
            "35555.00",
            "12905.00",
            "54.75",
        ),
        ({LINE_77: "350.00"}, "27755.00", "5105.00", "444.75"),
    ],
)
def test_the_partner_column_reaches_line_73_and_the_low_income_reduction(
    given: dict[str, str], line_73: str, line_84: str, line_87: str
) -> None:
    assert _figures(given) == (D(line_73), D(line_84), D(line_87))
