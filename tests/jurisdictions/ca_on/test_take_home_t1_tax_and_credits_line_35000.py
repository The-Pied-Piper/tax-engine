"""T1 General 2025 (5006-R, Ontario) line 118 / line 35000 "Add lines 115 to 117. Total federal
non-refundable tax credits", from the salary alone and with donations.

Line 35000 is "Add lines 115 to 117" (T1 General 5006-R, CRA 5006-R-25E, confirmed). Line 115 is
line 33800 (`ca/credit_amounts_at_credit_rate`), line 116 is line 34900
(`ca/donations_and_gifts_line_34900`, donations and gifts) and line 117 is line 34990
(`ca/top_up_tax_credit`, the Federal Worksheet). Line 35000 is one `core/sum` over the three,
rounded half-up to the cent with the shared `ca/cent_rounding` dataset, and produces
`ca/non_refundable_tax_credits`, a non-negative kind. Lines 34900 and 34990 are 0 for a salary-only
filer.

The real parts are composed beside a test-local header: the salary, the real Schedule 8 and T2204
parts, the real T1 taxable-income lines and inputs (line 23600 feeds line 30000), line 30000, line
84, line 31260, line 96, line 98, line 101, line 106, line 33500, line 33800, line 34900, line
34990, Schedule 9 and its allowable donations part, and the part under test. The form declaration
of line 35000 is test-local: its one export is line 35000.

The salary is the only input the caller gives, except in the donations cases, which add Schedule 9
line 12. Ontario resident, single filer, salary the only income, tax withheld 0, basic credits
only, as the take-home calculator states them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds, non_negative

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
FORM = "ca/t1_tax_and_credits"
LINE_33800 = "ca/credit_amounts_at_credit_rate"
LINE_34900 = "ca/donations_and_gifts_line_34900"
LINE_35000 = "ca/non_refundable_tax_credits"
LINE_12 = "ca/donations_and_gifts_line_12"
# The real parts composed beside the test's header: the salary, the real Schedule 8 and T2204
# parts, the real T1 taxable-income lines and inputs, lines 30000, 84, 31260, 96, 98, 101, 106,
# 33500 and 33800, and the part under test.
PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    *form_part_names("schedule_8"),
    *form_part_names("schedule_9_allowable_donations"),
    *form_part_names("t2204"),
    *form_part_names("t1_taxable_income", "t1_employment_income"),
    *form_part_names("t1_personal_amounts_copied_by_provinces"),
    *form_part_names("schedule_2"),
    *form_part_names("schedule_5"),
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
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The T1 tax and credits declaration, test-local: its one export is line 35000, the line under test.
T1_TAX_AND_CREDITS = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {LINE_35000}
    """)


def _sheet(
    take_home_service: TakeHomeService, salary: str, donations: str | None = None
) -> Worksheet:
    """The tax and credits sheet, with lines 33800, 34900 and 35000 on it."""
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if donations is not None:
        given.append(Artifact(bundled_kinds().kind(LINE_12), D(donations)))
    worksheets = take_home_service(HEADER, T1_TAX_AND_CREDITS, *PARTS).compute(
        TaxCalculationRequest(ONTARIO, 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    return sheet


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # $70,000: line 33800 alone (14.5% of 21,969.23), lines 34900 and 34990 being 0.
        ("70000", "3185.54"),
        # $20,000: line 33800 alone (14.5% of 18,744.75).
        ("20000", "2717.99"),
    ],
)
def test_line_35000_is_line_33800(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = _sheet(take_home_service, salary)
    kinds = bundled_kinds()

    line_35000 = sheet.get(kinds.kind(LINE_35000)).value
    assert line_35000 == D(expected)
    assert line_35000 == sheet.get(kinds.kind(LINE_33800)).value
    assert line_35000.as_tuple().exponent == -2


@pytest.mark.parametrize(
    ("salary", "donations", "line_34900"),
    [
        # Line 12 of 1,000: line 13 is 200 and line 14 is 800; taxable income is far below the
        # 253,414.00 threshold, so line 20 is 0 and line 21 is 800 x 29% = 232.00; line 22 is
        # 200 x 14.5% = 29.00; line 23 is 261.00.
        ("70000", "1000", "261.00"),
        # Line 12 of 100: line 13 is 100 and line 14 is 0, so only line 22 gives 100 x
        # 14.5% = 14.50.
        ("70000", "100", "14.50"),
    ],
)
def test_line_35000_adds_line_34900_to_line_33800(
    take_home_service: TakeHomeService, salary: str, donations: str, line_34900: str
) -> None:
    sheet = _sheet(take_home_service, salary, donations)
    kinds = bundled_kinds()

    assert sheet.get(kinds.kind(LINE_34900)).value == D(line_34900)
    assert sheet.get(kinds.kind(LINE_35000)).value == (
        sheet.get(kinds.kind(LINE_33800)).value + D(line_34900)
    )


def test_line_35000_names_lines_33800_34900_and_34990_and_its_rounding_in_the_trace(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "70000")

    assert (
        "Line 33800 (CA$3185.54) plus line 34900 (CA$0.00) plus line 34990 "
        "(CA$0.00) gives CA$3185.54 "
        "(rounded to the nearest cent)."
    ) in EnglishTraceRenderer().render_all(sheet.trace, sheet)


def test_the_line_35000_kind_is_registered_and_non_negative() -> None:
    kind = bundled_kinds().kind(LINE_35000)

    assert kind.identifier == LINE_35000
    assert non_negative(kind) is True
