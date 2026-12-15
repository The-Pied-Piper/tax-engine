"""The Newfoundland and Labrador adjusted family income (NL428 lines 88 to 93, both columns) end to
end.

Newfoundland and Labrador, 2025, the real manifest. Form NL428 (CRA 5001-C, 5001-c-25e.txt): lines
88 to 92 each have "Column 1 You" and "Column 2 Your spouse or common-law partner", "Line 93: Add
the amounts from line 92 of columns 1 and 2", line 99 is the amount from line 93, line 100 is
$40,460 when line 96 or line 97 is claimed and line 101 is line 99 less line 100.

Hand-computed at a salary of 42,000 with a partner net income of 8,000.00 (Schedule 5 line 4, asked
once) and line 96 claimed. Column 1 is 41,615.00 (the salary less the CPP deduction of 385.00) and
column 2 is 8,000.00, so line 93 is 49,615.00, line 101 is 49,615.00 - 40,460.00 = 9,155.00,
line 103 is 16% of it, 1,464.80, line 104 is 1,554.00 - 1,464.80 = 89.20 and line 105 is the tax of
2,262.48 less 89.20, 2,173.28. Without the partner line 93 is 41,615.00.
A partner UCCB repayment of 100.00 and RDSP income repayment of 50.00, UCCB income of 400.00 and
RDSP income of 250.25 make column 2 8,000.00 + 150.00 - 650.25 = 7,499.75 and line 93 49,114.75.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
NEWFOUNDLAND = JurisdictionCode("CA-NL")
PARTNER = {
    "ca/spouse_net_income_line_4": "8000",
    "ca/spouse_or_common_law_partner_on_december_31": "1",
    "ca-nl/nl428_reduction_for_spouse_or_common_law_partner_claimed_line_96": "1",
}
COLUMN_2_INPUTS = {
    "ca-nl/nl428_uccb_repayment_line_21300_column_2": "100.00",
    "ca-nl/nl428_rdsp_income_repayment_line_23200_column_2": "50.00",
    "ca-nl/nl428_uccb_income_line_11700_column_2": "400.00",
    "ca-nl/nl428_rdsp_income_line_12500_column_2": "250.25",
}
LINES = (
    "nl428_adjusted_family_income_line_93",
    "nl428_line_101",
    "nl428_line_103",
    "nl428_line_104",
    "nl428_newfoundland_and_labrador_tax_line_105",
)


def _inputs(given: dict[str, str]) -> list[Artifact[Any]]:
    kinds = artifact_kinds()
    return [Artifact(kinds.kind(n), kinds.kind(n).value_type(v)) for n, v in given.items()]


def _figures(salary: str, given: dict[str, str]) -> tuple[Decimal, ...]:
    kinds = artifact_kinds()
    request = TaxCalculationRequest(
        NEWFOUNDLAND, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)), *_inputs(given))
    )
    (nl428,) = build_tax_computation().compute(request)["ca-nl/nl428"]
    return tuple(D(nl428.get(kinds.kind(f"ca-nl/{line}")).value) for line in LINES)


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (PARTNER, ("49615.00", "9155.00", "1464.80", "89.20", "2173.28")),
        (
            {**PARTNER, **COLUMN_2_INPUTS},
            ("49114.75", "8654.75", "1384.76", "169.24", "2093.24"),
        ),
        ({}, ("41615.00", "17687.00", "2829.92", "0.00", "2431.96")),
    ],
)
def test_the_partner_column_reaches_line_93_and_the_tax(
    given: dict[str, str], expected: tuple[str, ...]
) -> None:
    assert _figures("42000", given) == tuple(D(figure) for figure in expected)


def test_the_marginal_rate_with_a_partner_is_what_a_hundred_dollar_raise_takes() -> None:
    inputs: dict[str, Decimal | int] = {
        "ca/spouse_net_income_line_4": D("8000"),
        "ca/spouse_or_common_law_partner_on_december_31": 1,
        "ca-nl/nl428_reduction_for_spouse_or_common_law_partner_claimed_line_96": 1,
    }
    low = build_take_home().compute(
        TakeHomeRequest(NEWFOUNDLAND, 2025, D("42000"), include_rates=True, inputs=inputs)
    )
    high = build_take_home().compute(TakeHomeRequest(NEWFOUNDLAND, 2025, D("42100"), inputs=inputs))
    assert low.marginal_tax_rate is not None

    # The marginal rate counts the income tax, CPP and EI together: the figures of a take-home.
    change = sum((f.amount for f in high.figures), D(0)) - sum(
        (f.amount for f in low.figures), D(0)
    )
    assert abs(change / 100 - low.marginal_tax_rate.value) <= D("0.0001")


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        # Net income 8,000.00; repayments 150.00 and income 650.25 as in the docstring.
        (
            {**PARTNER, **COLUMN_2_INPUTS},
            ("8000.00", "150.00", "8150.00", "650.25", "7499.75"),
        ),
        # A repayment given without a partner net income still counts: line 88 is blank, read as 0.
        (
            {"ca-nl/nl428_uccb_repayment_line_21300_column_2": "100.00"},
            (None, "100.00", "100.00", "0.00", "100.00"),
        ),
        # Nothing given: only the sums of the left-out inputs exist, and line 92 is 0.
        ({}, (None, "0.00", "0.00", "0.00", "0.00")),
    ],
)
def test_column_2_of_lines_88_to_92_reads_a_blank_as_0(
    given: dict[str, str], expected: tuple[str | None, ...]
) -> None:
    kinds = artifact_kinds()
    request = TaxCalculationRequest(
        NEWFOUNDLAND, 2025, (Artifact(EMPLOYMENT_INCOME, D("42000")), *_inputs(given))
    )
    (nl428,) = build_tax_computation().compute(request)["ca-nl/nl428"]
    lines = (
        "nl428_spouse_net_income_line_88",
        "nl428_spouse_uccb_rdsp_repayments_line_89",
        "nl428_spouse_family_income_line_90",
        "nl428_spouse_uccb_rdsp_income_line_91",
        "nl428_spouse_family_income_less_uccb_rdsp_line_92",
    )

    found = tuple(nl428.get(kinds.kind(f"ca-nl/{line}")) for line in lines)

    assert tuple(None if a.is_blank else a.value for a in found) == tuple(
        None if e is None else D(e) for e in expected
    )
