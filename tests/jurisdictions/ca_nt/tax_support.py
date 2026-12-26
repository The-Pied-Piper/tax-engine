"""Test support for the NT428 tax lines after the credits (Form NT428, CRA 5012-C, lines 52 to 66).

Every line test builds the engine over the real part of its line under a test-local header and a
test-local declaration of `ca-nt/nt428` that exports the line it reads, because the shared scaffold
owns the real ones. The credit lines (9 to 51) and Part A (lines 1 to 8) are the real parts, and
the real `nt428_credits.yaml` exports line 51 to the form. The salary is typed in, and a year of
birth where a test needs the age amount.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds

D = Decimal
FORM_NAME = "ca-nt/nt428"
__all__ = ["HEADER", "compute", "form", "value"]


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
        inputs.append(Artifact(kinds.kind(identifier), D(amount)))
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


# Lines 9 to 51 of the credits form, composed with the federal parts the credit lines read, and the
# real form declaration of `ca-nt/nt428_credits`, which exports line 51 to this form.
CREDIT_PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits.yaml",
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
    "nt428_credits_line_16_claim_check.yaml",
    "nt428_credits_line_17_input.yaml",
    "nt428_credits_line_18.yaml",
    "nt428_credits_line_19.yaml",
    "nt428_credits_line_20.yaml",
    "nt428_credits_line_21.yaml",
    "nt428_credits_line_22.yaml",
    "nt428_credits_line_23.yaml",
    "nt428_credits_line_24.yaml",
    *form_part_names("schedule_9"),
    "nt428_credits_line_26_input.yaml",
    "nt428_credits_line_26.yaml",
    "nt428_credits_line_27_input.yaml",
    "nt428_credits_line_28.yaml",
    "nt428_credits_line_29_input.yaml",
    "nt428_credits_line_29.yaml",
    "nt428_credits_line_30_input.yaml",
    "nt428_credits_line_31.yaml",
    "nt428_credits_line_32.yaml",
    "nt428_credits_line_33_input.yaml",
    "nt428_credits_line_34_input.yaml",
    "nt428_credits_line_35_input.yaml",
    "nt428_credits_line_36.yaml",
    "nt428_credits_line_37.yaml",
    "nt428_credits_line_38.yaml",
    "nt428_credits_line_40.yaml",
    "nt428_credits_line_41.yaml",
    "nt428_credits_line_42.yaml",
    "nt428_credits_line_43_input.yaml",
    "nt428_credits_line_44.yaml",
    "nt428_credits_line_45.yaml",
    "nt428_credits_line_47.yaml",
    "nt428_credits_line_48.yaml",
    "nt428_credits_line_49.yaml",
    "nt428_credits_line_50.yaml",
    "nt428_credits_line_51.yaml",
)

PART_A = tuple(f"nt428_line_{number}.yaml" for number in (1, 3, 4, 5, 6, 7, 8))
BASE_PARTS = (*CREDIT_PARTS, *PART_A)

CHAIN_53 = (*BASE_PARTS, "nt428_line_53_input.yaml")

CHAIN_54 = (*CHAIN_53, "nt428_line_54.yaml")

CHAIN_55 = (*CHAIN_54, "nt428_line_55.yaml")

CHAIN_56 = (*CHAIN_55, "nt428_line_56_input.yaml")

CHAIN_57 = (*CHAIN_56, "nt428_line_57_input.yaml")

CHAIN_58 = (*CHAIN_57, "nt428_line_58.yaml")

CHAIN_59 = (*CHAIN_58, "nt428_line_59.yaml")

CHAIN_60 = (*CHAIN_59, "nt428_line_60_input.yaml")

CHAIN_61 = (*CHAIN_60, "nt428_line_61.yaml")

CHAIN_62 = (*CHAIN_61, "nt428_line_62_input.yaml")

CHAIN_63 = (*CHAIN_62, "nt428_line_63.yaml")

CHAIN_65 = (*CHAIN_63, "nt428_line_65_input.yaml", "nt428_line_65.yaml")

CHAIN_66 = (*CHAIN_65, "nt428_line_66.yaml")
