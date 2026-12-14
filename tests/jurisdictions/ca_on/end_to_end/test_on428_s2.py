"""Schedule ON(S2) (2025, amounts transferred from a spouse or common-law partner) from typed
spouse figures: the form's real parts composed end to end, then wired into ON428 line 34 and 35.

Every S2 line part has its own module with its neighbours typed in. This module copies the real
`on428_s2*.yaml` parts (the header included: the form needs nothing from the filer's return) into a
temporary manifest beside a test-only header. Then the whole real return is run for a $70,000
salary with the same inputs.

Form text (CRA 5006-s2-25e.txt, Schedule ON(S2)): "Add lines 1 to 3." (line 4); "Enter the amount
from line 26000 of their return on line 5 if it is $52,886 or less. If it is more than $52,886,
enter the result of the following calculation: Amount from line 8 of their Form ON428 divided by
5.05%" (line 5); "Add lines 6 to 8." (line 9); "Line 5 minus line 9 (if negative, enter 0)"
(line 10); "Line 4 minus line 10 (if negative, enter 0)" (line 11). Form ON428 (5006-c-25e.txt):
"Line 34 and line 58640: Amounts transferred from your spouse or common-law partner (attach
Schedule ON(S2))"; "Line 35: Add lines 31 to 34."

Hand-computed. Lower-income spouse: line 4 is 1,234.50 + 1,500.25 + 2,000.75 = 4,735.50; line 5 is
their 4,000.00 (under 52,886); line 9 is 1,200.10 + 800.20 + 450.30 = 2,450.60; line 10 is
1,549.40; line 11 is 3,186.10. Higher-income spouse (69,335.00 taxable income, ON428 line 8 of
4,175.82): line 5 is 4,175.82 / 0.0505 = 82,689.50 (to the cent); with their credits of 12,747.00
(line 6) and 4,369.23 (line 7), line 9 is 17,116.23, line 10 is 65,573.27 and line 11 is 0.00. At
a $70,000 salary the filer's line 35 is 17,116.23 without a transfer, and 17,116.23 + 3,186.10 =
20,302.33 with it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34,
    ON428_CREDITS_WITH_TRANSFERS_LINE_35,
    ON428_S2_ADJUSTED_INCOME_LINE_10,
    ON428_S2_AMOUNTS_TRANSFERRED_LINE_11,
    ON428_S2_DEDUCTIONS_LINE_9,
    ON428_S2_SPOUSE_INCOME_LINE_5,
    ON428_S2_TRANSFERABLE_AMOUNTS_LINE_4,
)
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService

D = Decimal
CODE = JurisdictionCode("CA-ON")
HEADER = (
    "jurisdiction: CA-ON\nversion: 1\nvalid_from_tax_year: 2025\noutputs: []\ncapabilities: []\n"
)
FORM = "{}\n"
PARTS = tuple(part.name for part in sorted(ONTARIO_PARTS.glob("on428_s2*.yaml")))

LOW = {
    "on428_s2_age_amount_line_1": "1234.50",
    "on428_s2_pension_income_amount_line_2": "1500.25",
    "on428_s2_disability_amount_line_3": "2000.75",
    "on428_s2_spouse_taxable_income_line_5_input": "4000.00",
    "on428_s2_spouse_tax_line_5_input": "0",
    "on428_s2_line_6_input": "1200.10",
    "on428_s2_line_7_input": "800.20",
    "on428_s2_line_8_input": "450.30",
}
HIGH = {
    **LOW,
    "on428_s2_spouse_taxable_income_line_5_input": "69335.00",
    "on428_s2_spouse_tax_line_5_input": "4175.82",
    "on428_s2_line_6_input": "12747.00",
    "on428_s2_line_7_input": "4369.23",
    "on428_s2_line_8_input": "0",
}


def _given(figures: dict[str, str]) -> list[Artifact[Any]]:
    kinds = artifact_kinds()
    return [Artifact(kinds.kind(f"ca-on/{name}"), D(value)) for name, value in figures.items()]


def _s2(take_home_service: TakeHomeService, figures: dict[str, str]) -> Worksheet:
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(CODE, 2025, tuple(_given(figures)))
    )
    (sheet,) = worksheets["ca-on/on428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"4": "4735.50", "5": "4000.00", "9": "2450.60", "10": "1549.40", "11": "3186.10"}),
        (HIGH, {"4": "4735.50", "5": "82689.50", "9": "17116.23", "10": "65573.27", "11": "0.00"}),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"4": "0.00", "5": "0.00", "9": "0.00", "10": "0.00", "11": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    take_home_service: TakeHomeService, figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "4": ON428_S2_TRANSFERABLE_AMOUNTS_LINE_4,
        "5": ON428_S2_SPOUSE_INCOME_LINE_5,
        "9": ON428_S2_DEDUCTIONS_LINE_9,
        "10": ON428_S2_ADJUSTED_INCOME_LINE_10,
        "11": ON428_S2_AMOUNTS_TRANSFERRED_LINE_11,
    }
    sheet = _s2(take_home_service, figures)

    assert {line: sheet.get(kinds[line]).value for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


def test_the_form_carries_its_title(take_home_service: TakeHomeService) -> None:
    assert _s2(take_home_service, LOW).form_title == (
        "Schedule ON(S2): Provincial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_the_transfer_reaches_on428_line_34_and_line_35_of_the_whole_return() -> None:
    given = [Artifact(EMPLOYMENT_INCOME, D("70000")), *_given(LOW)]
    (on428_tax,) = build_tax_computation().compute(TaxCalculationRequest(CODE, 2025, tuple(given)))[
        "ca-on/on428_tax"
    ]

    assert on428_tax.get(ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34).value == D("3186.10")
    assert on428_tax.get(ON428_CREDITS_WITH_TRANSFERS_LINE_35).value == D("20302.33")


def test_a_salary_only_return_has_no_transfer_and_line_35_is_unchanged() -> None:
    given = (Artifact(EMPLOYMENT_INCOME, D("70000")),)
    (on428_tax,) = build_tax_computation().compute(TaxCalculationRequest(CODE, 2025, given))[
        "ca-on/on428_tax"
    ]

    assert on428_tax.get(ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34).value == D("0.00")
    assert on428_tax.get(ON428_CREDITS_WITH_TRANSFERS_LINE_35).value == D("17116.23")
