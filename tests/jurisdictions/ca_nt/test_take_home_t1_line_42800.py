"""T1 line 42800 reads NT428 line 66 (Northwest Territories tax), 2025.

Form text (Form NT428, CRA 5012-C): "Line 66: Line 63 minus line 65 (if negative, enter "0") Enter
this amount on line 42800 of your return. Northwest Territories tax =". The form supplies line 66 as
`ca/provincial_tax.amount`, the name the T1 form reads, so the T1's line 42800
(`ca/provincial_tax_line_42800`, line 147) is line 66 at every salary: 50.05 / 595.27 / 3,249.33 /
18,364.45 at $20,000 / $30,000 / $70,000 / $200,000. The test composes the real federal parts, the
real NT428 parts and the real form declaration with a test-local header and T1 declaration.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.jurisdictions.ca_nt.tax_support import CHAIN_66, HEADER

D = Decimal
T1 = "ca/t1_tax_and_credits"
LINE_42800 = "ca/provincial_tax_line_42800"
LINE_43500 = "ca/total_payable"
LINE_66 = "ca-nt/nt428_northwest_territories_tax_line_66"
T1_PARTS = (
    *form_part_names("schedule_9", "schedule_9_allowable_donations", "t691"),
    *form_part_names("t1_personal_amounts_copied_by_provinces"),
    *form_part_names("schedule_2"),
    *form_part_names("schedule_5"),
    "t1_tax_and_credits_line_76.yaml",
    "t1_tax_and_credits_line_84.yaml",
    "t1_tax_and_credits_line_96.yaml",
    "t1_tax_and_credits_line_98.yaml",
    "t1_tax_and_credits_line_101.yaml",
    "t1_tax_and_credits_line_105.yaml",
    "t1_tax_and_credits_line_106.yaml",
    "t1_tax_and_credits_line_107.yaml",
    "t1_tax_and_credits_line_108.yaml",
    "t1_tax_and_credits_line_109.yaml",
    "t1_tax_and_credits_line_110.yaml",
    "t1_tax_and_credits_line_111.yaml",
    "t1_tax_and_credits_line_33200.yaml",
    "t1_tax_and_credits_line_33500.yaml",
    "t1_tax_and_credits_line_33800.yaml",
    "t1_tax_and_credits_line_34900.yaml",
    "t1_tax_and_credits_line_34990.yaml",
    "t1_tax_and_credits_line_35000.yaml",
    "t1_tax_and_credits_line_40425.yaml",
    "t1_tax_and_credits_line_125.yaml",
    "t1_tax_and_credits_line_40400.yaml",
    "t1_tax_and_credits_line_42900.yaml",
    "t1_tax_and_credits_line_128.yaml",
    "t1_tax_and_credits_line_40500_inputs.yaml",
    "t1_tax_and_credits_line_130.yaml",
    "t1_tax_and_credits_line_132.yaml",
    "t1_tax_and_credits_line_40600_inputs.yaml",
    "t1_tax_and_credits_line_40600.yaml",
    "t1_tax_and_credits_line_41600.yaml",
    "t1_tax_and_credits_line_41700.yaml",
    "t1_tax_and_credits_line_42000.yaml",
    "t1_tax_and_credits_line_43500.yaml",
)
T1_FORM = dedent(f"""\
    form:
      name: {T1}
      required: true
      exports:
        - {LINE_42800}
        - {LINE_43500}
    """)


@pytest.mark.parametrize(
    ("salary", "line_66"),
    [("20000", "50.05"), ("30000", "595.27"), ("70000", "3249.33"), ("200000", "18364.45")],
)
def test_t1_line_42800_is_nt428_line_66(
    take_home_service: TakeHomeService, salary: str, line_66: str
) -> None:
    service = take_home_service(HEADER, T1_FORM, "nt428.yaml", *CHAIN_66, *T1_PARTS)

    worksheets = service.compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-NT"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )

    (t1,) = worksheets[T1]
    (nu,) = worksheets["ca-nt/nt428"]
    assert nu.get(northwest_territories_kinds().kind(LINE_66)).value == D(line_66)
    assert t1.get(northwest_territories_kinds().kind(LINE_42800)).value == D(line_66)
