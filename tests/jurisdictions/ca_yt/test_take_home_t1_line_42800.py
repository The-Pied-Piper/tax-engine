"""T1 line 42800 reads YT428 line 79 (Yukon tax), 2025.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 79: Line 76 minus line 78 (if negative, enter "0")
Enter this amount on line 42800 of your return. Yukon tax =". The form supplies line 79 as
`ca/provincial_tax.amount`, the name the T1 form reads, so the T1's line 42800
(`ca/provincial_tax_line_42800`, line 147) is line 79 at every salary: 0.00 / 280.59 / 2,619.67 /
16,001.15 at $20,000 / $30,000 / $70,000 / $200,000. The test composes the real federal parts, the
real YT428 parts and the real form declaration with a test-local header and T1 declaration, and
the 365 days and 365 additional days of Form T2222 of a full-year resident.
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
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_79, HEADER
from tests.jurisdictions.ca_yt.yt428_support import DAYS

D = Decimal
T1 = "ca/t1_tax_and_credits"
LINE_42800 = "ca/provincial_tax_line_42800"
LINE_43500 = "ca/total_payable"
LINE_79 = "ca-yt/yt428_yukon_tax_line_79"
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
    ("salary", "line_79"),
    [("20000", "0.00"), ("30000", "280.59"), ("70000", "2619.67"), ("200000", "16001.15")],
)
def test_t1_line_42800_is_yt428_line_79(
    take_home_service: TakeHomeService, salary: str, line_79: str
) -> None:
    service = take_home_service(
        HEADER, T1_FORM, "yt428.yaml", *CHAIN_79, *T1_PARTS, other_forms=(S2,)
    )

    worksheets = service.compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-YT"),
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(yukon_kinds().kind("ca/t2222_line_1_days"), DAYS[0]),
                Artifact(yukon_kinds().kind("ca/t2222_line_2_days"), DAYS[1]),
            ),
        )
    )

    (t1,) = worksheets[T1]
    (yt,) = worksheets["ca-yt/yt428"]
    assert yt.get(yukon_kinds().kind(LINE_79)).value == D(line_79)
    assert t1.get(yukon_kinds().kind(LINE_42800)).value == D(line_79)
