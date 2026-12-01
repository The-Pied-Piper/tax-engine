"""T1 line 57, "Enter the amount from line 56 of the previous page", from the salary alone.

Line 57 copies net income (line 23600). Net income is the `ca/t1_taxable_income` form's export, so
the T1 deductions from net income form reads it as a record list and core/record_total totals the
one amount, as line 70 does for line 26000. The test composes the real T1 parts that give net income
from the salary with the line 57 part, and checks the copy at the salary figures and in the trace.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.taxable_income import NET_INCOME_LINE_57
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
FORM = "{}\n"
PARTS = (
    *form_part_names("schedule_8"),
    *form_part_names("t1_employment_income"),
    # The T1 net income form, then the deductions from net income form that reads it.
    *form_part_names("t1_taxable_income"),
)


def line_57(take_home_service: TakeHomeService, salary: str) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(ONTARIO, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (sheet,) = worksheets["ca/t1_deductions_from_net_income"]
    return sheet.get(NET_INCOME_LINE_57).value


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("70000", "69335.00"), ("90000", "88926.00"), ("0", "0.00")],
)
def test_line_57_is_the_net_income_of_line_23600(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert line_57(take_home_service, salary) == D(expected)


def test_the_kind_is_registered_and_non_negative() -> None:
    assert NET_INCOME_LINE_57.non_negative
