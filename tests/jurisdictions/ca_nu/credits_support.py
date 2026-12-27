"""Test support for the NU428 credit lines (Form NU428, CRA 5014-C, lines 9 to 52).

Every line test builds the engine over the real part of its line under a test-local header and a
test-local form declaration that exports the line it reads, because the shared scaffold owns the
real ones. The salary is typed in; the federal parts the CPP and EI lines read are the real ones.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.record_list import RecordList
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.support import nunavut_kinds

D = Decimal
FORM_NAME = "ca-nu/nu428_credits"
HEADER = dedent("""\
    jurisdiction: CA-NU
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The real parts of NU428 line 18, in order: the column form of the chart, its input, the count of
# one child, the lower net income claim (with line 12 it reads), line 63710, the printed $1,200 and
# line 18. The chart reads line 16, so a test that composes these parts alone adds DEPENDANT_PARTS
# first.
CHART_PARTS = (
    "nu428_credits_line_12.yaml",
    "nu428_credits_line_18_chart.yaml",
    "nu428_credits_line_18_chart_input.yaml",
    "nu428_credits_line_18_chart_counted.yaml",
    "nu428_credits_line_18_chart_dependant_year.yaml",
    "nu428_credits_line_18_chart_dependant_amount.yaml",
    "nu428_credits_line_18_chart_not_dependant.yaml",
    "nu428_credits_line_18_chart_eligible.yaml",
    "nu428_credits_line_18_lower_income_claim.yaml",
    "nu428_credits_line_63710.yaml",
    "nu428_credits_line_18_amount.yaml",
    "nu428_credits_line_18.yaml",
)
# The real parts of NU428 lines 14 to 16, the form whose line 16 the chart reads.
DEPENDANT_PARTS = (
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
)
# The T1 employment income form owns the salary input; Schedule 8, T2204 and the T1 lines copied by
# provinces give the CPP and EI amounts and the self-employed amounts the credits copy.
SALARY_PARTS = form_part_names("t1_employment_income")
FEDERAL_PARTS = (
    *SALARY_PARTS,
    *form_part_names(
        "schedule_2",
        "schedule_5",
        "schedule_8",
        "t2204",
        "t1_lines_copied_by_provinces",
        "t1_taxable_income",
    ),
)
# The real parts of Schedule NU(S2), the form whose line 13 NU428 line 36 reads, and the answers
# that give it a transfer of 3,000.30 (a disability amount, the spouse's other figures 0.00).
NU428_S2_PARTS = (
    "nu428_s2.yaml",
    "nu428_s2_inputs.yaml",
    "nu428_s2_line_2.yaml",
    "nu428_s2_line_3.yaml",
    "nu428_s2_line_6.yaml",
    "nu428_s2_line_7.yaml",
    "nu428_s2_line_11.yaml",
    "nu428_s2_line_12.yaml",
    "nu428_s2_line_13.yaml",
)
SPOUSE_TRANSFER_OF_3000_30 = {
    "ca-nu/nu428_s2_disability_amount_line_4": "3000.30",
    "ca-nu/nu428_s2_spouse_taxable_income_line_7_input": "0.00",
    "ca-nu/nu428_s2_line_8_input": "0.00",
    "ca-nu/nu428_s2_line_9_input": "0.00",
    "ca-nu/nu428_s2_line_10_input": "0.00",
}


def form(*exports: str) -> str:
    """The test-local declaration of the NU428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def children(*born: tuple[int, int, int]) -> Artifact[Any]:
    """The shared list of children, one record for each date of birth (year, month, day)."""
    kinds = nunavut_kinds()
    list_kind: Any = kinds.kind("ca/children")
    fields = [kinds.kind(f"ca/child_birth_{part}") for part in ("year", "month", "day")]
    records = [dict(zip(fields, date, strict=True)) for date in born]
    return Artifact(list_kind, RecordList(list_kind.fields, records))


def compute(
    service: TaxComputationService,
    salary: str,
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Any:
    """The NU428 form's worksheet for a salary, any optional inputs a test types in and the
    children with the dates of birth in `born`."""
    kinds = nunavut_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if born:
        inputs.append(children(*born))
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, int(amount) if kind.value_type is int else D(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def value(sheet: Any, identifier: str) -> Decimal:
    """The amount of the line `identifier` on the worksheet."""
    return D(sheet.get(nunavut_kinds().kind(identifier)).value)
