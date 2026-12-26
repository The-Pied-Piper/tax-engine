"""Test support for the NT428 credit lines (Form NT428, CRA 5012-C, lines 9 to 51).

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
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds

D = Decimal
FORM_NAME = "ca-nt/nt428_credits"
HEADER = dedent("""\
    jurisdiction: CA-NT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The T1 employment income form owns the salary input; Schedule 8, T2204 and the T1 lines copied by
# provinces give the CPP and EI amounts and the self-employed amounts the credits copy.
SALARY_PARTS = form_part_names("t1_employment_income")
FEDERAL_PARTS = (
    *SALARY_PARTS,
    *form_part_names(
        "schedule_5", "schedule_8", "t2204", "t1_lines_copied_by_provinces", "t1_taxable_income"
    ),
)


# Schedule NT(S2), test-local, for a test that composes line 35 of the credits form without the
# schedule: it takes line 12, which line 35 reads across the forms, as an input of 0.
NT428_S2_FORM = (
    "form:\n  name: ca-nt/nt428_s2\n  required: true\n  exports:\n"
    "    - ca-nt/nt428_s2_amounts_transferred_line_12\n"
    "inputs:\n"
    "  - name: ca-nt/nt428_s2_amounts_transferred_line_12\n"
    '    title: "Territorial amounts transferred from your spouse or common-law partner"\n'
    '    reference: "12"\n'
    "    unit: ca/cad\n"
    "    required: false\n"
    '    default: "0"\n'
    '    basis: "Line 12"\n'
)


def form(*exports: str) -> str:
    """The test-local declaration of the NT428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def compute(
    service: TaxComputationService,
    salary: str,
    given: dict[str, str] | None = None,
    birth_year: int | None = None,
) -> Any:
    """The NT428 form's worksheet for a salary, a year of birth and any optional inputs a test types
    in."""
    kinds = northwest_territories_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, int(amount) if kind.value_type is int else D(amount)))
    if birth_year is not None:
        inputs.append(Artifact(BIRTH_YEAR, birth_year))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def value(sheet: Any, identifier: str) -> Decimal:
    """The amount of the line `identifier` on the worksheet."""
    return D(sheet.get(northwest_territories_kinds().kind(identifier)).value)
