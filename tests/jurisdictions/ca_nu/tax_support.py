"""Test support for the NU428 tax lines after the credits (Form NU428, CRA 5014-C, lines 53 to 66).

Every line test builds the engine over the real part of its line under a test-local header and a
test-local declaration of `ca-nu/nu428` that exports the line it reads, because the shared scaffold
owns the real ones. The credit lines (9 to 52) and Part A (lines 1 to 8) are the real parts, and
the real `nu428_credits.yaml` exports line 52 to the form. The salary is typed in.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    NU428_S2_PARTS,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds

D = Decimal
FORM_NAME = "ca-nu/nu428"
__all__ = ["HEADER", "compute", "form", "value"]


def form(*exports: str) -> str:
    """The test-local declaration of the NU428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def compute(
    service: TaxComputationService, salary: str, given: dict[str, str] | None = None
) -> Any:
    """The NU428 form's worksheet for a salary and any optional inputs a test types in."""
    kinds = nunavut_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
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


# Lines 9 to 52 of the credits form, composed with the federal parts the credit lines read, and the
# real form declaration of `ca-nu/nu428_credits`, which exports line 52 to this form.
CREDIT_PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_9", "t691"),
    "nu428_credits.yaml",
    "nu428_credits_line_9.yaml",
    "nu428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nu428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nu428_credits_line_10.yaml",
    "nu428_credits_line_11.yaml",
    "nu428_credits_line_12.yaml",
    "nu428_credits_line_13.yaml",
    "nu428_credits_eligible_dependant.yaml",
    "nu428_credits_line_14.yaml",
    "nu428_credits_line_15.yaml",
    "nu428_credits_line_16.yaml",
    "nu428_credits_line_16_copy.yaml",
    "nu428_credits_line_16_claim_check.yaml",
    "nu428_credits_line_17_input.yaml",
    *CHART_PARTS,
    "nu428_credits_line_19.yaml",
    "nu428_credits_line_20.yaml",
    "nu428_credits_line_21.yaml",
    "nu428_credits_line_22.yaml",
    "nu428_credits_line_23.yaml",
    "nu428_credits_line_24.yaml",
    "nu428_credits_line_25.yaml",
    "nu428_credits_line_27_input.yaml",
    "nu428_credits_line_27.yaml",
    "nu428_credits_line_28_input.yaml",
    "nu428_credits_line_29.yaml",
    "nu428_credits_line_30_input.yaml",
    "nu428_credits_line_30.yaml",
    "nu428_credits_line_31_input.yaml",
    "nu428_credits_line_32.yaml",
    "nu428_credits_line_33.yaml",
    "nu428_credits_line_34_input.yaml",
    "nu428_credits_line_35_input.yaml",
    "nu428_credits_line_36.yaml",
    *NU428_S2_PARTS,
    "nu428_credits_line_37.yaml",
    "nu428_credits_line_38.yaml",
    "nu428_credits_line_39.yaml",
    "nu428_credits_line_41.yaml",
    "nu428_credits_line_42.yaml",
    "nu428_credits_line_43.yaml",
    "nu428_credits_line_44.yaml",
    "nu428_credits_line_45.yaml",
    "nu428_credits_line_46.yaml",
    "nu428_credits_line_48.yaml",
    "nu428_credits_line_49.yaml",
    "nu428_credits_line_50.yaml",
    "nu428_credits_line_51.yaml",
    "nu428_credits_line_52.yaml",
)

PART_A = tuple(f"nu428_line_{number}.yaml" for number in (1, 3, 4, 5, 6, 7, 8))
BASE_PARTS = (*CREDIT_PARTS, *PART_A)

CHAIN_54 = (*BASE_PARTS, "nu428_line_54_input.yaml")

CHAIN_55 = (*CHAIN_54, "nu428_line_55.yaml")

CHAIN_56 = (*CHAIN_55, "nu428_line_56.yaml")

CHAIN_57 = (*CHAIN_56, "nu428_line_57_input.yaml")

# Lines 57 and 58 each follow line 56 and are read together by line 59.
CHAIN_58 = (*CHAIN_56, "nu428_line_58.yaml")

CHAIN_59 = (*CHAIN_57, "nu428_line_58.yaml", "nu428_line_59.yaml")

CHAIN_60 = (*CHAIN_59, "nu428_line_60.yaml")

CHAIN_61 = (*CHAIN_60, "nu428_line_61.yaml")

CHAIN_62 = (*CHAIN_61, "nu428_line_62.yaml")

CHAIN_63 = (*CHAIN_62, "nu428_line_63_input.yaml")

CHAIN_64 = (*CHAIN_63, "nu428_line_64.yaml")

CHAIN_65 = (*CHAIN_64, "nu428_line_65_input.yaml", "nu428_line_65.yaml")

CHAIN_66 = (*CHAIN_65, "nu428_line_66.yaml")
