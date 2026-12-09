"""Schedule 8 (Quebec edition 5005-S8, 2025, QPP contributions) from the salary alone: Quebec's own
form (`ca-qc/schedule_8`, the `schedule_8*.yaml` parts beside the manifest), one test per printed
line.

Line 11 reads the Quebec figure and line A condition c) the Quebec 73 or older test. This module
composes a test-only Quebec header (the real header's other forms are not built yet) with the real
Schedule 8 parts and types in only the gross salary (`ca/employment_income`). The service is
built over the Quebec package list of `tests/jurisdictions/ca_qc/support.py`, as Quebec is not
in `registrations.JURISDICTIONS`. This is not a worked return: no return file, no slips, one form.
The form keeps the federal titles
("Required base contributions on CPP pensionable earnings"); the Quebec edition prints "QPP", and
the owner accepted the shared wording for 2025. A filer who lived alone, or is a
tenant, gets the same figures: these lines do not read those answers. Lines 25 and 28 are the Part
2a route, as the federal precedent builds it (the owner's ruling of 19 Nov 2026). With lines 8
and 21 blank, the printed text would send a negative line 24 to Part 2b or Part 4, which limit
the credit to contributions actually paid; this module does not build that route.

Form text: CRA 5005-S8 (2025), Schedule 8 Part 2 (page 3), form 5005-S8 raw text under
canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s8/:
"Line 1 and line 50329: Total QPP pensionable earnings from box 26 of all of your T4 slips (if
box 26 is blank, enter the amount from box 14) (maximum $81,200 per slip)"; "Line 2: Enter
whichever is less: amount from line D of Part 1 or line 1."; "Line 4: Line 2 minus line 3 (if
negative, enter "0")"; "Line 5: Line 2 minus line 4 (if negative, enter "0")"; "Line 7: Line 5
minus line 6 (if negative, enter "0") (maximum $67,800)"; "Line 11: amount from line 7 multiplied
by 5.4% (maximum $3,661.20)"; "Line 12: amount from line 7 multiplied by 1% (maximum $678.00)";
"Line 22: Amount from line 4 multiplied by 4% (maximum $396.00)"; "Line 25: Enter the amount from
line 15. Enter this amount (in dollars and cents) on line 30800 of your return."; "Line 28: Line 26
plus line 27. Enter this amount (in dollars and cents) on line 22215 of your return."

The expected figures are hand-computed from the printed lines for a full year (12 months: line B
71,300.00, line D 81,200.00, line E 3,500.00; line 3 is line B), not from a CRA example.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import ValidationError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions import ca_qc
from tax_engine.jurisdictions.ca.catalog.deductions import (
    CPP_MONTHS,
    CPP_MONTHS_LINE_A,
    CPP_PART_3_LINE_2,
    CPP_PART_3_LINE_4,
    CPP_PART_3_LINE_5,
    CPP_PART_3_LINE_7,
    CPP_PART_3_LINE_11,
    CPP_PART_3_LINE_12,
    CPP_PART_3_LINE_22,
    SCHEDULE_8_CPP_BASE_CONTRIBUTIONS_ON_RETURN,
    SCHEDULE_8_CPP_ENHANCED_CONTRIBUTIONS_ON_RETURN,
)
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_MONTH, BIRTH_YEAR
from tax_engine.jurisdictions.ca.catalog.rc381_cpp_qpp import (
    T4_CPP_PENSIONABLE_EARNINGS_OUTSIDE_QUEBEC,
)
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, schedule_8_parts

D = Decimal
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The composed folder needs a form declaration beside the header; Schedule 8's own parts follow.
FORM_PART = "capabilities: []\n"
# The real Quebec T1 employment income parts: Schedule 8 line 1 reads line 10100 from that form.
T1_EMPLOYMENT_INCOME_PARTS = form_part_names("t1_employment_income")


def schedule_8(
    take_home_service: TakeHomeService,
    salary: str,
    months: int | None = None,
    birth_year: int | None = None,
    birth_month: int | None = None,
) -> Worksheet:
    given: list[Artifact[Decimal] | Artifact[int]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if months is not None:
        given.append(Artifact(CPP_MONTHS, months))
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    if birth_month is not None:
        given.append(Artifact(BIRTH_MONTH, birth_month))
    worksheets = take_home_service(
        HEADER, FORM_PART, *T1_EMPLOYMENT_INCOME_PARTS, *schedule_8_parts(), *T1_BIRTH_YEAR_PARTS
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets["ca-qc/schedule_8"]
    return sheet


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "20000.00"), ("70000", "70000.00"), ("200000", "81200.00")]
)
def test_line_1_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 1: the salary, at most 81,200.00 per slip.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(T4_CPP_PENSIONABLE_EARNINGS_OUTSIDE_QUEBEC).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "20000.00"), ("70000", "70000.00"), ("200000", "81200.00")]
)
def test_line_2_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 2: the lesser of line D (81,200.00) and line 1.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_2).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "0.00"), ("70000", "0.00"), ("200000", "9900.00")]
)
def test_line_4_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 4: line 2 less line 3 (71,300.00), not below 0.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_4).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "20000.00"), ("70000", "70000.00"), ("200000", "71300.00")]
)
def test_line_5_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 5: line 2 less line 4, not below 0.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_5).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "16500.00"), ("70000", "66500.00"), ("200000", "67800.00")]
)
def test_line_7_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 7: line 5 less line 6 (3,500.00), not below 0, at most 67,800.00.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_7).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "891.00"), ("70000", "3591.00"), ("200000", "3661.20")]
)
def test_line_11_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 11: 5.4% of line 7, at most 3,661.20 (the federal 4.95% would give 3,291.75 at 70,000).
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_11).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "165.00"), ("70000", "665.00"), ("200000", "678.00")]
)
def test_line_12_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 12: 1% of line 7, at most 678.00.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_12).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "0.00"), ("70000", "0.00"), ("200000", "396.00")]
)
def test_line_22_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 22: 4% of line 4, at most 396.00.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(CPP_PART_3_LINE_22).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "891.00"), ("70000", "3591.00"), ("200000", "3661.20")]
)
def test_line_25_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 25: the line 15 copy of line 11, for T1 line 30800.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(SCHEDULE_8_CPP_BASE_CONTRIBUTIONS_ON_RETURN).value == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "165.00"), ("70000", "665.00"), ("200000", "1074.00")]
)
def test_line_28_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    # Line 28: lines 12 and 22 added, for T1 line 22215.
    sheet = schedule_8(take_home_service, salary)

    assert sheet.get(SCHEDULE_8_CPP_ENHANCED_CONTRIBUTIONS_ON_RETURN).value == D(expected)


@pytest.mark.parametrize(("year", "line_11"), [(1952, "0.00"), (1930, "0.00")])
def test_line_a_is_0_for_a_filer_73_or_older_at_the_end_of_2025(
    take_home_service: TakeHomeService, year: int, line_11: str
) -> None:
    # 5005-S8 Part 1 condition c): "You were 73 years of age or older at the end of 2025 ... enter
    # "0" on line A". Born in 1952 or earlier.
    sheet = schedule_8(take_home_service, "70000", birth_year=year)

    assert sheet.get(CPP_PART_3_LINE_11).value == D(line_11)


@pytest.mark.parametrize("year", [1953, 1954, 1990])
def test_a_filer_under_73_keeps_the_months_even_if_70_or_older(
    take_home_service: TakeHomeService, year: int
) -> None:
    # Born in 1953 or 1954 is 71 or 72 at the end of 2025: the federal 70 rule does not apply to
    # the Quebec form, which prints 73.
    sheet = schedule_8(take_home_service, "70000", birth_year=year)

    assert sheet.get(CPP_PART_3_LINE_11).value == D("3591.00")


@pytest.mark.parametrize("year", [2008, 2015])
def test_line_a_is_0_for_a_filer_under_18_all_year(
    take_home_service: TakeHomeService, year: int
) -> None:
    # 5005-S8 Part 1 condition a): only a filer who turned 18 in 2025 gets months; born in 2008 or
    # later is under 18 for all of 2025, so none.
    sheet = schedule_8(take_home_service, "70000", birth_year=year)

    assert sheet.get(CPP_PART_3_LINE_11).value == D("0.00")


def test_a_filer_born_in_2007_keeps_the_typed_months(take_home_service: TakeHomeService) -> None:
    # Born in 2007 turns 18 during 2025: the year alone does not give the months, so the typed
    # ones stay: 6 months halve the line 7 maximum to 33,900.00, and 5.4% of it is 1,830.60.
    sheet = schedule_8(take_home_service, "70000", birth_year=2007, months=6)

    assert sheet.get(CPP_PART_3_LINE_11).value == D("1830.60")


@pytest.mark.parametrize("year", [None, 1953, 2007])
def test_a_blank_or_whole_year_free_birth_year_leaves_line_a_as_typed(
    take_home_service: TakeHomeService, year: int | None
) -> None:
    # No year, or a year with no whole-year case (born 1953 is 72, born 2007 turns 18 in 2025):
    # line A stays the default 12 and line 11 is the full-year figure.
    sheet = schedule_8(take_home_service, "70000", birth_year=year)

    assert sheet.get(CPP_PART_3_LINE_11).value == D("3591.00")


def test_the_birth_year_decides_the_whole_year_cases_over_typed_months(
    take_home_service: TakeHomeService,
) -> None:
    # Born in 1952 is 73 at the end of 2025 (condition c): 0 whatever months are typed in.
    sheet = schedule_8(take_home_service, "70000", months=12, birth_year=1952)

    assert sheet.get(CPP_PART_3_LINE_11).value == D("0.00")


@pytest.mark.parametrize(
    ("month", "months", "line_11"),
    [(1, 11, "3356.10"), (7, 5, "1525.50"), (11, 1, "305.10"), (12, 0, "0.00")],
)
def test_a_filer_born_in_2007_pays_the_months_after_the_month_of_birth(
    take_home_service: TakeHomeService, month: int, months: int, line_11: str
) -> None:
    # 5005-S8 Part 1 condition a): "Enter the number of months in the year after the month you
    # turned 18 on line A". Born in July 2007 is August to December, 5 months: line B 29,708.33,
    # line E 1,458.33, line 7 is 28,250.00 and 5.4% of it is 1,525.50. Each month is 305.10.
    sheet = schedule_8(take_home_service, "70000", birth_year=2007, birth_month=month)

    assert sheet.get(CPP_MONTHS_LINE_A).value == months
    assert sheet.get(CPP_PART_3_LINE_11).value == D(line_11)


@pytest.mark.parametrize("month", [1, 12])
def test_a_month_of_birth_does_not_shorten_the_year_of_a_filer_who_turns_70(
    take_home_service: TakeHomeService, month: int
) -> None:
    # The Quebec form has no turn-70 condition, so born in 1955 is the full 12 months.
    sheet = schedule_8(take_home_service, "70000", birth_year=1955, birth_month=month)

    assert sheet.get(CPP_MONTHS_LINE_A).value == 12


def test_a_filer_turning_18_with_a_month_cannot_also_type_other_months(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(ValidationError, match="part-year"):
        schedule_8(take_home_service, "70000", months=6, birth_year=2007, birth_month=7)


def test_a_month_of_birth_outside_1_to_12_is_refused(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(ValidationError, match="birth_month"):
        schedule_8(take_home_service, "70000", birth_year=2007, birth_month=13)


@pytest.mark.parametrize(("year", "month", "months"), [(1952, 3, 0), (1953, 1, 12), (2008, 3, 0)])
def test_a_whole_year_case_decides_line_a_whatever_the_month_of_birth(
    take_home_service: TakeHomeService, year: int, month: int, months: int
) -> None:
    sheet = schedule_8(take_home_service, "70000", birth_year=year, birth_month=month)

    assert sheet.get(CPP_MONTHS_LINE_A).value == months


def test_a_filer_turning_18_may_type_the_full_12_months_with_a_month_of_birth(
    take_home_service: TakeHomeService,
) -> None:
    sheet = schedule_8(take_home_service, "70000", months=12, birth_year=2007, birth_month=7)

    assert sheet.get(CPP_MONTHS_LINE_A).value == 5


def test_the_part_has_one_step_for_each_condition_and_ends_at_line_a() -> None:
    path = Path(ca_qc.__file__).parent / "manifests" / "2025" / "schedule_8_line_a.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/schedule_8"}
    steps = part["capabilities"]
    assert [(step["name"], step["produces"]["output"]) for step in steps] == [
        ("core/count_at_most_figure", "ca/cpp_months_checked"),
        ("core/first_record_count", "ca/schedule_8_birth_year"),
        ("core/first_record_count", "ca/schedule_8_birth_month"),
        ("ca/count_by_conditions", "ca/cpp_not_under_18_all_year"),
        ("ca/count_by_conditions", "ca/cpp_not_70_or_older_all_year"),
        ("ca/count_by_conditions", "ca/cpp_turned_18_in_year"),
        ("ca/months_after_birth_month", "ca/cpp_months_after_birth_month"),
        ("core/multiply_counts", "ca/cpp_months_by_whole_year_conditions"),
        ("core/lesser_of_counts", "ca/cpp_months_line_a"),
    ]
    assert steps[4]["params"] == {"conditions": "ca-qc/qpp_not_73_or_older_conditions"}
    assert steps[-1]["reference"] == "A"
    assert steps[-1]["consumes"] == {
        "counts": ["ca/cpp_months_by_whole_year_conditions", "ca/cpp_months_after_birth_month"]
    }
    assert [step.get("reference") for step in steps[:-1]] == [None] * 8
