"""Test support for the PE428 credit lines (Form PE428, CRA 5002-C, lines 9 to 26).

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
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

D = Decimal
FORM_NAME = "ca-pe/pe428"
HEADER = dedent("""\
    jurisdiction: CA-PE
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


# Schedule PE(S2), test-local, for a test that composes line 38 of the credits form without the
# schedule: it takes line 12, which line 38 reads across the forms, as an input of 0.
PE428_S2_FORM = (
    "form:\n  name: ca-pe/pe428_s2\n  required: true\n  exports:\n"
    "    - ca-pe/pe428_s2_amounts_transferred_line_12\n"
    "inputs:\n"
    "  - name: ca-pe/pe428_s2_amounts_transferred_line_12\n"
    '    title: "Provincial amounts transferred from your spouse or common-law partner"\n'
    '    reference: "12"\n'
    "    unit: ca/cad\n"
    "    required: false\n"
    '    default: "0"\n'
    '    basis: "Line 12"\n'
)


def form(*exports: str) -> str:
    """The test-local declaration of the PE428 form, exporting the lines a test reads."""
    listed = "".join(f"    - {name}\n" for name in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}capabilities: []\n"


def children(*born: tuple[int, int, int]) -> Artifact[Any]:
    """The shared list of children, one record for each date of birth (year, month, day)."""
    kinds = prince_edward_island_kinds()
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
    """The PE428 form's worksheet for a salary, any optional inputs a test types in and the
    children with the dates of birth in `born`."""
    kinds = prince_edward_island_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if born:
        inputs.append(children(*born))
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, kind.value_type(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def value(sheet: Any, identifier: str) -> Decimal:
    """The amount of the line `identifier` on the worksheet."""
    return D(sheet.get(prince_edward_island_kinds().kind(identifier)).value)


# The real parts of PE428 line 18, in order: the column form of the chart, its input, the months of
# one child, the lower net income claim (with lines 12 and 68 it reads), line 58229, the printed
# $100 and line 18.
CHART_PARTS = (
    "pe428_line_12.yaml",
    "pe428_line_68.yaml",
    "pe428_line_18_chart.yaml",
    "pe428_line_18_chart_input.yaml",
    "pe428_line_18_chart_months.yaml",
    "pe428_line_18_lower_income_claim.yaml",
    "pe428_line_18_months.yaml",
    "pe428_line_18_amount.yaml",
    "pe428_line_18.yaml",
)

# Lines 9 to 25 of the form, composed with the federal parts the CPP and EI lines read.
BASE_PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_5"),
    "pe428_line_9.yaml",
    "pe428_line_10_worksheet_lines_2_to_3.yaml",
    "pe428_line_10_worksheet_lines_4_to_7.yaml",
    "pe428_line_10.yaml",
    "pe428_line_11.yaml",
    "pe428_line_12.yaml",
    "pe428_line_13.yaml",
    "pe428_line_14.yaml",
    "pe428_line_15.yaml",
    "pe428_line_16.yaml",
    "pe428_line_17_input.yaml",
    *CHART_PARTS,
    "pe428_line_19.yaml",
    "pe428_line_20.yaml",
    "pe428_line_21.yaml",
    "pe428_line_22.yaml",
    "pe428_line_23.yaml",
    "pe428_line_24.yaml",
    "pe428_line_25.yaml",
)

CHAIN_30 = (
    *BASE_PARTS,
    "pe428_line_27_input.yaml",
    "pe428_line_27.yaml",
    "childrens_wellness_tax_credit.yaml",
    "childrens_wellness_tax_credit_inputs.yaml",
    "childrens_wellness_tax_credit_claim.yaml",
    "pe428_line_28.yaml",
    "pe428_line_29_input.yaml",
    "pe428_line_30.yaml",
)

CHAIN_34 = (
    *CHAIN_30,
    "pe428_line_31_input.yaml",
    "pe428_line_32_input.yaml",
    "pe428_line_33_input.yaml",
    "pe428_line_33.yaml",
    "pe428_line_34.yaml",
)

CHAIN_39 = (
    *CHAIN_34,
    "pe428_line_35.yaml",
    "pe428_line_36_input.yaml",
    "pe428_line_37_input.yaml",
    "pe428_line_38.yaml",
    "pe428_line_39.yaml",
)

CHAIN_48 = (*CHAIN_39, "pe428_line_47_input.yaml", "pe428_line_48.yaml")

CHAIN_50 = (*CHAIN_48, "pe428_line_50.yaml")

DONATION_PARTS = form_part_names("schedule_9")

CHAIN_53 = (
    *CHAIN_50,
    *DONATION_PARTS,
    "pe428_line_51.yaml",
    "pe428_line_52.yaml",
    "pe428_line_53.yaml",
)

CHAIN_54 = (*CHAIN_53, "pe428_line_54.yaml")

PART_A = tuple(f"pe428_line_{number}.yaml" for number in (1, 3, 4, 5, 6, 7, 8))
PARTS_TO_54 = (*CHAIN_54, *form_part_names("t1_taxable_income"), *PART_A)

CHAIN_57 = (*PARTS_TO_54, "pe428_line_56_input.yaml", "pe428_line_57.yaml")

CHAIN_59 = (*CHAIN_57, "pe428_line_59.yaml")

CHAIN_62 = (*CHAIN_59, "pe428_line_60_input.yaml", "pe428_line_61_input.yaml", "pe428_line_62.yaml")

CHAIN_63 = (*CHAIN_62, "pe428_line_63.yaml")

CHAIN_65 = (*CHAIN_63, "pe428_line_64_input.yaml", "pe428_line_65.yaml")

CHAIN_67 = (*CHAIN_65, "pe428_line_66_input.yaml", "pe428_line_67.yaml")

CHAIN_68 = (*CHAIN_67, "pe428_line_68.yaml")

CHAIN_69 = (*CHAIN_68, "pe428_line_69.yaml")

CHAIN_70 = (*CHAIN_69, "pe428_line_69_column_2_input.yaml", "pe428_line_70.yaml")

CHAIN_71 = (*CHAIN_70, "pe428_line_71.yaml")

CHAIN_72 = (*CHAIN_71, "pe428_line_71_column_2_input.yaml", "pe428_line_72.yaml")

CHAIN_73 = (*CHAIN_72, "pe428_line_73.yaml")

CHAIN_75 = (*CHAIN_73, "pe428_line_75.yaml")

CHAIN_81 = (
    *CHAIN_75,
    "pe428_line_76.yaml",
    "pe428_line_77_input.yaml",
    "pe428_line_78_input.yaml",
    "pe428_line_79_input.yaml",
    "pe428_line_80_input.yaml",
    "pe428_line_80_amount.yaml",
    "pe428_line_80.yaml",
    "pe428_line_81.yaml",
)

EXPORTS_80 = (
    "ca-pe/pe428_tax_line_67",
    "ca-pe/pe428_net_income_line_68",
    "ca-pe/pe428_uccb_repayment_line_69",
    "ca-pe/pe428_family_income_line_70",
    "ca-pe/pe428_uccb_income_line_71",
    "ca-pe/pe428_adjusted_family_income_line_72",
    "ca-pe/pe428_adjusted_family_income_line_73",
    "ca-pe/low_income_reduction_basic",
    "ca-pe/dependent_children_amount_line_80",
    "ca-pe/pe428_reduction_for_dependent_children_line_80",
    "ca-pe/pe428_low_income_reductions_total_line_81",
)

CHAIN_83 = (*CHAIN_81, "pe428_line_83.yaml")

CHAIN_84 = (*CHAIN_83, "pe428_line_84.yaml")

CHAIN_86 = (*CHAIN_84, "pe428_line_86.yaml")

CHAIN_87 = (*CHAIN_86, "pe428_line_87.yaml")

CHAIN_88 = (*CHAIN_87, "pe428_line_88.yaml")

CHAIN_90 = (*CHAIN_88, "pe428_line_89_input.yaml", "pe428_line_90.yaml")

CHAIN_92 = (*CHAIN_90, "pe428_line_92_input.yaml", "pe428_line_92.yaml")

CHAIN_93 = (*CHAIN_92, "pe428_line_93.yaml")

CHAIN_96 = (
    *CHAIN_93,
    "pe428_line_94_input.yaml",
    "pe428_line_95_input.yaml",
    "pe428_line_96.yaml",
)

CHAIN_97 = (*CHAIN_96, "pe428_line_97.yaml")

# Every real line part of the form, lines 1 to 97.
ALL_PARTS = CHAIN_97
