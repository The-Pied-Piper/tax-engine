"""Test support for the YT428 tax lines after the credits (Form YT428, CRA 5011-C, lines 50 to 79).

Every line test builds the engine over the real part of its line under a test-local header and a
test-local declaration of `ca-yt/yt428` that exports the line it reads, because the shared scaffold
owns the real ones. The credit lines (9 to 49) and Part A (lines 1 to 8) are the real parts, and the
real `yt428_credits.yaml` exports line 49 to the form. The salary is typed in, with the 365 days and
365 additional days of Form T2222 of a full-year resident living alone, with no trips (the owner's
ruling for the territories, 1 Dec 2026).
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
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.yt428_support import DAYS

D = Decimal
FORM_NAME = "ca-yt/yt428"
__all__ = ["HEADER", "compute", "form", "value"]


def form(*exports: str) -> str:
    """The test-local declaration of the YT428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def compute(
    service: TaxComputationService, salary: str, given: dict[str, str] | None = None
) -> Any:
    """The YT428 form's worksheet for a salary and any optional inputs a test types in."""
    kinds = yukon_kinds()
    inputs: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(kinds.kind("ca/t2222_line_1_days"), DAYS[0]),
        Artifact(kinds.kind("ca/t2222_line_2_days"), DAYS[1]),
    ]
    for identifier, amount in (given or {}).items():
        inputs.append(Artifact(kinds.kind(identifier), D(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-YT"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def value(sheet: Any, identifier: str) -> Decimal:
    """The amount of the line `identifier` on the worksheet."""
    return D(sheet.get(yukon_kinds().kind(identifier)).value)


# Lines 9 to 49 of the credits form, composed with the federal parts the credit lines read, and the
# real form declaration of `ca-yt/yt428_credits`, which exports line 49 to this form.
CREDIT_PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_9", "t2222", "schedule_8", "t691"),
    "yt428_credits.yaml",
    "yt428_credits_line_9.yaml",
    "yt428_credits_line_10.yaml",
    "yt428_credits_line_11_input.yaml",
    "yt428_credits_line_12_input.yaml",
    "yt428_credits_line_13_input.yaml",
    "yt428_credits_line_14_input.yaml",
    "yt428_credits_line_15_input.yaml",
    "yt428_credits_line_16.yaml",
    "yt428_credits_line_17.yaml",
    "yt428_credits_line_18.yaml",
    "yt428_credits_line_19.yaml",
    "yt428_credits_line_20.yaml",
    "yt428_credits_line_21.yaml",
    "yt428_credits_line_22_input.yaml",
    "yt428_credits_line_23_input.yaml",
    "yt428_credits_line_24.yaml",
    "yt428_credits_line_25_input.yaml",
    "yt428_credits_line_25.yaml",
    "yt428_credits_line_26_input.yaml",
    "yt428_credits_line_27_input.yaml",
    "yt428_credits_line_28.yaml",
    "yt428_credits_line_30.yaml",
    "yt428_credits_line_31_input.yaml",
    "yt428_credits_line_32_input.yaml",
    "yt428_credits_line_33_input.yaml",
    "yt428_credits_line_34.yaml",
    "yt428_credits_line_35.yaml",
    "yt428_credits_line_36.yaml",
    "yt428_credits_line_38.yaml",
    "yt428_credits_line_39.yaml",
    "yt428_credits_line_40.yaml",
    "yt428_credits_line_41.yaml",
    "yt428_credits_line_42.yaml",
    "yt428_credits_line_43.yaml",
    "yt428_credits_line_45.yaml",
    "yt428_credits_line_46.yaml",
    "yt428_credits_line_47.yaml",
    "yt428_credits_line_48.yaml",
    "yt428_credits_line_49.yaml",
)

PART_A = tuple(f"yt428_line_{number}.yaml" for number in (1, 3, 4, 5, 6, 7, 8))
BASE_PARTS = (*CREDIT_PARTS, *PART_A)

CHAIN_51 = (*BASE_PARTS, "yt428_line_51_input.yaml")
CHAIN_52 = (*CHAIN_51, "yt428_line_52.yaml")
CHAIN_53 = (*CHAIN_52, "yt428_line_53.yaml")
# Lines 54 and 55 each follow line 53 and are read together by line 56.
CHAIN_55 = (*CHAIN_53, "yt428_line_55.yaml")
CHAIN_56 = (*CHAIN_55, "yt428_line_54_input.yaml", "yt428_line_56.yaml")
CHAIN_57 = (*CHAIN_56, "yt428_line_57.yaml")
CHAIN_58 = (*CHAIN_57, "yt428_line_58.yaml")
CHAIN_59 = (*CHAIN_58, "yt428_line_59.yaml")
CHAIN_62 = (*CHAIN_59, "yt428_line_61_input.yaml", "yt428_line_62.yaml")
# Lines 63 and 64 are the optional business investment credit inputs, summed by line 65; line 67
# reads lines 65 and 62; lines 74, 76, 78 and 79 follow, with the optional inputs of lines 75 and
# 78.
CHAIN_65 = (
    *CHAIN_62,
    "yt428_line_63_input.yaml",
    "yt428_line_64_input.yaml",
    "yt428_line_65.yaml",
)
CHAIN_67 = (*CHAIN_65, "yt428_line_67.yaml")
CHAIN_74 = (*CHAIN_67, "yt428_line_74.yaml")
CHAIN_76 = (*CHAIN_74, "yt428_line_75_input.yaml", "yt428_line_76.yaml")
CHAIN_78 = (*CHAIN_76, "yt428_line_78_input.yaml", "yt428_line_78.yaml")
CHAIN_79 = (*CHAIN_78, "yt428_line_79.yaml")
