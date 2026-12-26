"""Test support for the YT428 credit lines (Form YT428, CRA 5011-C, lines 9 to 28).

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
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_yt.support import yukon_kinds

D = Decimal
FORM_NAME = "ca-yt/yt428_credits"
HEADER = dedent("""\
    jurisdiction: CA-YT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# Schedule YT(S2), declared apart for the tests of YT428 line 33 and the lines after it: its line
# 13 is an input read as 0 and an export, as the part reads it as a record list. The real form is
# pinned by the end-to-end test of the schedule.
S2 = dedent("""\
    form:
      name: ca-yt/yt428_s2
      required: true
      exports:
        - ca-yt/yt428_s2_amounts_transferred_line_13
    inputs:
      - name: ca-yt/yt428_s2_amounts_transferred_line_13
        required: false
        default: "0"
        basis: "Schedule YT(S2) line 13, as a test stand-in"
    """)
# The T1 employment income form owns the salary input; Schedule 8, T2204 and the T1 lines copied by
# provinces give the CPP and EI amounts and the self-employed amounts the credits copy.
SALARY_PARTS = form_part_names("t1_employment_income")
FEDERAL_PARTS = (
    *SALARY_PARTS,
    *form_part_names(
        "schedule_5",
        "schedule_8",
        "t2204",
        "t1_lines_copied_by_provinces",
        "t1_taxable_income",
        "t1_personal_amounts_copied_by_provinces",
    ),
)


def form(*exports: str) -> str:
    """The test-local declaration of the YT428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def compute(
    service: TaxComputationService, salary: str, given: dict[str, str] | None = None
) -> Any:
    """The YT428 form's worksheet for a salary and any optional inputs a test types in."""
    kinds = yukon_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, int(amount) if kind.value_type is int else D(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-YT"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def value(sheet: Any, identifier: str) -> Decimal:
    """The amount of the line `identifier` on the worksheet."""
    return D(sheet.get(yukon_kinds().kind(identifier)).value)
