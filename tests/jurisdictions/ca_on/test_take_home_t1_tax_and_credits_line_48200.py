"""T1 General 2025 (5006-R, Ontario) line 48200 "Total credits", from the salary alone.

5006-R-25E: "Line 166 and line 48200: Add lines 150 to 165.
Total credits". The take-home filer has four of those credits. T1 line 45000 is the EI overpayment:
T2204 line 15, "Enter whichever is less: amount from line 9 or line 14. If this amount is more than
$1, enter it on line 45000 of your return." T1 line 45200 is the refundable medical expense
supplement: line 16 of the Federal Worksheet, "Enter this amount on line 45200 of your return."
T1 line 45300 is the Canada workers benefit: Schedule 6 line 28, "If you are not completing Step
3, enter this amount on line 45300 of your return." T1 line 47900 is the provincial or territorial
credits, blank in Ontario.

Lines 45000, 45300 and 47900 are exports of the first part of the T1 tax and credits form
(`ca/t1_tax_and_credits`) and line 45200 an export of the Federal Worksheet, which reads line 33200
of that first part. Line 48200 is in the form's second part (`ca/t1_refund_or_balance_owing`), so
the worksheet can sit between the parts. The engine lets one form read another form's exports only
as a record list, so each of the four is a `core/record_total` step of the second part, and line
48200 is a `core/sum` of the four, rounded to the cent by `ca/cent_rounding`, producing the
signed kind `ca/total_credits`.

The test composes the real salary, Schedule 8, T1 taxable income, T2204 and Schedule 6 parts and the
real parts under test. The headers and the form declarations are test-local, and so is the Federal
Worksheet: its one step takes the salary as the supplement, a made-up figure (the worksheet itself
is pinned in its own tests), so the sum shows the supplement as a part of line 48200. The salary is
the only input. Ontario resident, single filer, salary the only income, tax withheld 0, basic
credits only.

The T2204 line 15 edge: line 15 counts only when more than $1. Run through the real parts, line 15
is 1.01 at a salary of 2,032.32 (counted) and 1.00 at 2,032.33 (not more than $1, counts as 0);
so the edge is between those two salaries. The EI overpayment exists only below
a salary of about 2,033 and the CWB only above about 3,000, so no salary has both non-zero.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.trace import BlankFallbackLine
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds, non_negative

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
FORM = "ca/t1_tax_and_credits"
REFUND_FORM = "ca/t1_refund_or_balance_owing"
WORKSHEET_FORM = "ca/federal_worksheet_line_45200"
LINE_45200 = "ca/refundable_medical_expense_supplement"
LINE_45000 = "ca/ei_overpayment_line_45000"
LINE_45300 = "ca/cwb_line_45300"
LINE_47900 = "ca/provincial_credits_line_47900"
LINE_48200 = "ca/total_credits"
PARTS = (
    *form_part_names("schedule_8"),
    *form_part_names("t1_taxable_income", "t1_employment_income"),
    *form_part_names("t2204"),
    *form_part_names("schedule_6"),
    "t1_tax_and_credits_line_45000.yaml",
    "t1_tax_and_credits_line_45300.yaml",
    "t1_tax_and_credits_line_47900.yaml",
    "t1_refund_or_balance_owing_line_48200.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The T1 tax and credits declaration, test-local: its exports are lines 45000, 45300 and 47900, the
# only lines composed here.
T1_TAX_AND_CREDITS = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {LINE_45000}
        - {LINE_45300}
        - {LINE_47900}
    """)
# The second part's declaration, test-local: its one export is line 48200.
T1_REFUND_OR_BALANCE_OWING = dedent(f"""\
    form:
      name: {REFUND_FORM}
      required: true
      exports:
        - {LINE_48200}
    """)
# The Federal Worksheet stand-in: the supplement is the salary, so that line 48200 shows it.
WORKSHEET = dedent(f"""\
    form:
      name: {WORKSHEET_FORM}
      required: true
      exports:
        - {LINE_45200}
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: {LINE_45200}
    """)


def _sheets(take_home_service: TakeHomeService, salary: str) -> tuple[Worksheet, Worksheet]:
    """The tax and credits sheet (lines 45000, 45300 and 47900) and the refund or balance owing
    sheet (line 48200) of one run."""
    worksheets = take_home_service(
        HEADER, T1_TAX_AND_CREDITS, *PARTS, other_forms=(T1_REFUND_OR_BALANCE_OWING, WORKSHEET)
    ).compute(TaxCalculationRequest(ONTARIO, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)))
    (t1_sheet,) = worksheets[FORM]
    (refund_sheet,) = worksheets[REFUND_FORM]
    return t1_sheet, refund_sheet


def _sheet(take_home_service: TakeHomeService, salary: str) -> Worksheet:
    return _sheets(take_home_service, salary)[1]


def _figures(take_home_service: TakeHomeService, salary: str) -> tuple[Decimal, Decimal, Decimal]:
    """Line 45000, line 45300 and line 48200 for a salary."""
    t1_sheet, refund_sheet = _sheets(take_home_service, salary)
    kinds = bundled_kinds()
    return (
        t1_sheet.get(kinds.kind(LINE_45000)).value,
        t1_sheet.get(kinds.kind(LINE_45300)).value,
        refund_sheet.get(kinds.kind(LINE_48200)).value,
    )


@pytest.mark.parametrize(
    ("salary", "ei_overpayment", "cwb", "total"),
    [
        # EI premiums are at the cap and the CWB is fully reduced: only the supplement (the salary).
        ("70000", "0.00", "0.00", "70000.00"),
        # No overpayment; Schedule 6 line 28 is 1,633.00, plus the supplement.
        ("20000", "0.00", "1633.00", "21633.00"),
        # T2204 line 15 is 22.96 (more than $1) and counts; the CWB is 0.00 at this salary.
        ("2010", "22.96", "0.00", "2032.96"),
        # Last cent where line 15 is more than $1: 1.01 counts.
        ("2032.32", "1.01", "0.00", "2033.33"),
        # First cent where line 15 is not more than $1 (it is exactly 1.00): it counts as 0.
        ("2032.33", "0.00", "0.00", "2032.33"),
    ],
)
def test_line_48200_is_the_ei_overpayment_plus_the_supplement_plus_the_cwb(
    take_home_service: TakeHomeService,
    salary: str,
    ei_overpayment: str,
    cwb: str,
    total: str,
) -> None:
    line_45000, line_45300, line_48200 = _figures(take_home_service, salary)

    assert line_45000 == D(ei_overpayment)
    assert line_45300 == D(cwb)
    assert line_48200 == D(total)
    assert line_48200.as_tuple().exponent == -2


def test_the_line_45000_kind_is_registered_and_non_negative() -> None:
    kind = bundled_kinds().kind(LINE_45000)

    assert kind.identifier == LINE_45000
    assert non_negative(kind) is True


def test_the_line_45300_kind_is_registered_and_non_negative() -> None:
    kind = bundled_kinds().kind(LINE_45300)

    assert kind.identifier == LINE_45300
    assert non_negative(kind) is True


def test_the_total_credits_kind_stays_registered_and_signed() -> None:
    kind = bundled_kinds().kind(LINE_48200)

    assert kind.identifier == LINE_48200
    assert non_negative(kind) is False


def test_line_48200_names_the_four_credits_and_its_rounding_in_the_trace(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "70000")

    assert (
        '"Employment insurance (EI) overpayment" (CA$0.00) plus '
        '"Refundable medical expense supplement (use Federal Worksheet)" (CA$70000.00) plus '
        '"Canada workers benefit (CWB)" (CA$0.00) plus '
        '"Provincial or territorial credits" (CA$0.00) gives CA$70000.00 '
        "(rounded to the nearest cent)."
    ) in EnglishTraceRenderer().render_all(sheet.trace, sheet)


@pytest.mark.parametrize(("salary", "total"), [("70000", "70000.00"), ("20000", "21633.00")])
def test_ontarios_blank_line_47900_is_taken_as_0_in_line_48200(
    take_home_service: TakeHomeService, salary: str, total: str
) -> None:
    t1_sheet, sheet = _sheets(take_home_service, salary)
    kinds = bundled_kinds()

    assert t1_sheet.get(kinds.kind(LINE_47900)).is_blank
    assert sheet.get(kinds.kind(LINE_48200)).value == D(total)


def test_line_48200_prints_a_left_blank_row_for_the_blank_line_47900(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "70000")
    kind = bundled_kinds().kind("ca/provincial_credits_from_line_47900_line_48200")

    (blank,) = [
        each for each in sheet.trace if isinstance(each, BlankFallbackLine) and each.kind is kind
    ]
    assert blank.fallback == 0
    rows = EnglishTraceRenderer().render_all(sheet.trace, sheet)
    assert any("Left blank, taken as" in row and "0.00" in row for row in rows)
