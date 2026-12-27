"""Quebec's own Schedule 6 (5005-S6, 2025, Canada workers benefit, Step 2) from the salary and the
eligible dependant answer: the real `ca-qc/schedule_6` parts, one test per printed line.

Quebec prints its own version of the form with a column for a filer with an eligible dependant and
no eligible spouse. The form is Quebec's own (`ca-qc/schedule_6`, the `schedule_6*.yaml` parts
beside the manifest), not the shared `ca/schedule_6` with dataset swaps, because lines 19, 21 and
24 choose their figure by the answer to line 38100. This module composes a test-only Quebec header
(the real header's other forms are not built yet) that composes Schedule 8, the real Schedule 6
parts and the real Quebec T1 parts (5005-R Steps 2 and 3) that supply line 7's net income, and
types in the gross salary (`ca/employment_income`) and, where a case says so, the answer to line
38100. The service is built over the Quebec package list of
`tests/jurisdictions/ca_qc/support.py`, as Quebec is not in `registrations.JURISDICTIONS`. This is
not a worked return: no return file, no slips, one form. A filer who lived alone, or is a tenant,
gets the same figures: these lines do not read those answers.
The spouse's columns are built: a filer with a spouse and no partner figures is
computed as if the spouse had no income.

Form text: CRA 5005-S6 (2025), Schedule 6, Canada Workers Benefit (pages 4 and 5), raw text under
canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s6/:
"Line 17: If you had an eligible spouse or you had both an eligible spouse and an eligible
dependant, enter $3,600. If not, enter $2,400."; "Line 18: Line 16 minus line 17 (if negative,
enter "0")"; "Line 19: If you had an eligible dependant but did not have an eligible spouse, enter
20%. If you had both an eligible spouse and an eligible dependant, enter 23.9%. If not, enter
37.3%."; "Line 20: Line 18 multiplied by the percentage from line 19"; "Line 21: If you did not
have an eligible spouse or an eligible dependant, enter $3,812.06. If you had an eligible spouse
but did not have an eligible dependant, enter $5,943.38. If you had an eligible dependant but did
not have an eligible spouse, enter $2,044.00. ..."; "Line 22: Enter whichever is less: amount from
line 20 or line 21."; "Line 24: If you did not have an eligible spouse or an eligible dependant,
enter $14,170.05. If you had an eligible spouse but did not have an eligible dependant, enter
$21,787.19. If you had an eligible dependant but did not have an eligible spouse, enter
$14,341.56. ..."; "Line 25: Line 23 minus line 24 (if negative, enter "0")"; "Line 26: Rate 20%";
"Line 27: Line 25 multiplied by the percentage from line 26"; "Line 28: Line 22 minus line 27 (if
negative, enter "0") If you are not completing Step 3, enter this amount on line 45300 of your
return."

The expected figures are hand-computed from the printed lines (line 23, the adjusted family net
income, is the net income of 5005-R line 23600: the salary less the Schedule 8 enhanced QPP
deduction, 15.00 at $5,000, 165.00 at $20,000, 665.00 at $70,000 and 1,074.00 at $200,000), not
from a CRA example. Line 20 and line 27 round half-up to the cent.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import (
    T1_BIRTH_YEAR_PARTS,
    quebec_kinds,
    schedule_6_parts,
    schedule_8_parts,
)

D = Decimal
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The real Quebec T1 parts that give Schedule 6 line 7 its net income. Every other T1 input is blank
# for a salary-only filer. Schedule 6 is Quebec's own form, composed from its real parts.
T1_PARTS = sorted(
    path.name
    for pattern in ("t1_employment_income*.yaml", "t1_taxable_income*.yaml")
    for path in QUEBEC_PARTS.glob(pattern)
)
FORM_PART = "capabilities: []\n"
FORM = "ca-qc/schedule_6"
DEPENDANT = "ca-qc/cwb_eligible_dependant_line_38100"
PARENT_OF_A_CHILD = "ca/parent_of_a_child"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
ELIGIBLE_SPOUSE = "ca-qc/cwb_eligible_spouse_line_38101"
PARTNER_DIED = "ca-qc/cwb_partner_died_on_or_before_june_30"
# The Quebec kind of each printed line (every `ca/cwb_*` kind of the shared form, as `ca-qc/cwb_*`).
LINES = {
    "17": "ca-qc/cwb_base_amount_line_17",
    "18": "ca-qc/cwb_working_income_over_base_amount",
    "19": "ca-qc/cwb_rate_line_19",
    "20": "ca-qc/cwb_working_income_rate_line_20",
    "21": "ca-qc/cwb_maximum_line_21",
    "22": "ca-qc/cwb_basic_benefit_line_22",
    "24": "ca-qc/cwb_reduction_threshold_line_24",
    "25": "ca-qc/cwb_net_income_over_base_amount",
    "27": "ca-qc/cwb_reduction_line_27",
    "28": "ca-qc/cwb_benefit_line_28",
}


def schedule_6(
    take_home_service: TakeHomeService,
    salary: str,
    dependant: int | None = None,
    spouse: int | None = None,
    partner: str | None = None,
    line_38101: int | None = None,
    partner_died: int | None = None,
    failed_condition: str | None = None,
) -> Worksheet:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(Artifact(quebec_kinds().kind("ca-qc/cwb_spouse_working_income"), D(partner)))
        given.append(Artifact(quebec_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
    if spouse is not None:
        given.append(Artifact(quebec_kinds().kind(SPOUSE), spouse))
        if spouse and partner is None:
            given.append(Artifact(quebec_kinds().kind("ca/spouse_net_income_line_4"), D(0)))
    if line_38101 is not None:
        given.append(Artifact(quebec_kinds().kind(ELIGIBLE_SPOUSE), line_38101))
    if partner_died is not None:
        given.append(Artifact(quebec_kinds().kind(PARTNER_DIED), partner_died))
    if failed_condition is not None:
        given.append(Artifact(quebec_kinds().kind(failed_condition), 1))
    if dependant is not None:
        given.append(Artifact(quebec_kinds().kind(DEPENDANT), dependant))
        given.append(Artifact(quebec_kinds().kind(PARENT_OF_A_CHILD), dependant))
    worksheets = take_home_service(
        HEADER, FORM_PART, *schedule_6_parts(), *schedule_8_parts(), *T1_PARTS, *T1_BIRTH_YEAR_PARTS
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets[FORM]
    return sheet


def figure(sheet: Worksheet, line: str) -> Any:
    return sheet.get(quebec_kinds().kind(LINES[line])).value


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 16 (the salary) less line 17 (2,400.00).
        ("20000", "17600.00"),
        ("70000", "67600.00"),
        ("200000", "197600.00"),
    ],
)
def test_line_18_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "18") == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 18 x 37.3% (line 19): 17,600 x 0.373 = 6,564.80.
        ("20000", "6564.80"),
        ("70000", "25214.80"),
        ("200000", "73704.80"),
    ],
)
def test_line_20_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "20") == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # The lesser of line 20 and line 21 (3,812.06): line 21 at every salary here.
        ("20000", "3812.06"),
        ("70000", "3812.06"),
        ("200000", "3812.06"),
    ],
)
def test_line_22_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "22") == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 23 (19,835.00; 69,335.00; 198,926.00) less line 24 (14,170.05).
        ("20000", "5664.95"),
        ("70000", "55164.95"),
        ("200000", "184755.95"),
    ],
)
def test_line_25_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "25") == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 25 x 20% (line 26): 5,664.95 x 0.20 = 1,132.99.
        ("20000", "1132.99"),
        ("70000", "11032.99"),
        ("200000", "36951.19"),
    ],
)
def test_line_27_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "27") == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 22 less line 27, floored at 0: 3,812.06 - 1,132.99 = 2,679.07; then negative.
        ("20000", "2679.07"),
        ("70000", "0.00"),
        ("200000", "0.00"),
    ],
)
def test_line_28_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = schedule_6(take_home_service, salary)

    assert figure(sheet, "28") == D(expected)


@pytest.mark.parametrize("answer", [None, 0])
def test_lines_17_19_21_and_24_print_the_no_dependant_figures(
    take_home_service: TakeHomeService, answer: int | None
) -> None:
    # A filer who is not a parent has no eligible dependant, whatever line 38100 says.
    sheet = schedule_6(take_home_service, "20000", answer)

    assert {line: figure(sheet, line) for line in ("17", "19", "21", "24")} == {
        "17": D("2400.00"),
        "19": D("0.373"),
        "21": D("3812.06"),
        "24": D("14170.05"),
    }


def test_lines_19_21_and_24_print_the_eligible_dependant_figures(
    take_home_service: TakeHomeService,
) -> None:
    # Line 17 prints the same $2,400 for a filer with a dependant and no spouse.
    sheet = schedule_6(take_home_service, "20000", 1)

    assert {line: figure(sheet, line) for line in ("17", "19", "21", "24")} == {
        "17": D("2400.00"),
        "19": D("0.2"),
        "21": D("2044.00"),
        "24": D("14341.56"),
    }


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        # Line 18 is 2,600.00; line 20 is 20% of it; line 21 does not bind; line 23 (4,985.00) is
        # under line 24, so line 25 is 0 and nothing is reduced.
        (
            "5000",
            {
                "18": "2600.00",
                "20": "520.00",
                "22": "520.00",
                "25": "0.00",
                "27": "0.00",
                "28": "520.00",
            },
        ),
        # Line 18 is 17,600.00; line 20 is 3,520.00, over line 21 (2,044.00). Line 25 is 19,835.00
        # less 14,341.56 = 5,493.44; line 27 is 1,098.688, so 1,098.69; line 28 is 945.31.
        (
            "20000",
            {
                "18": "17600.00",
                "20": "3520.00",
                "22": "2044.00",
                "25": "5493.44",
                "27": "1098.69",
                "28": "945.31",
            },
        ),
        # Line 25 is 69,335.00 less 14,341.56 = 54,993.44; line 27 is 10,998.688, so 10,998.69,
        # over line 22, so line 28 is 0.
        (
            "70000",
            {
                "18": "67600.00",
                "20": "13520.00",
                "22": "2044.00",
                "25": "54993.44",
                "27": "10998.69",
                "28": "0.00",
            },
        ),
    ],
)
def test_the_eligible_dependant_column_matches_the_printed_form(
    take_home_service: TakeHomeService, salary: str, expected: dict[str, str]
) -> None:
    sheet = schedule_6(take_home_service, salary, 1)

    assert {line: figure(sheet, line) for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


@pytest.mark.parametrize(
    ("dependant", "spouse", "expected"),
    [
        # An eligible spouse and no eligible dependant: the third printed column of lines 21 and
        # 24; the "If not" rate of line 19 (37.3%).
        (0, 1, {"17": "3600.00", "19": "0.373", "21": "5943.38", "24": "21787.19"}),
        # Both an eligible spouse and an eligible dependant: the fourth printed column.
        (1, 1, {"17": "3600.00", "19": "0.239", "21": "3808.23", "24": "22007.75"}),
    ],
)
def test_lines_17_19_21_and_24_print_the_eligible_spouse_figures(
    take_home_service: TakeHomeService, dependant: int, spouse: int, expected: dict[str, str]
) -> None:
    sheet = schedule_6(take_home_service, "20000", dependant, spouse)

    assert {line: figure(sheet, line) for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


@pytest.mark.parametrize(
    ("dependant", "expected"),
    [
        # Line 16 is 30,000; line 18 is 26,400.00 (line 17 3,600.00); line 20 is 37.3% of it,
        # 9,847.20, over line 21 (5,943.38). Line 23 is 29,735.00; line 25 is 29,735.00 less
        # 21,787.19 = 7,947.81; line 27 is 1,589.562, so 1,589.56; line 28 is 4,353.82.
        (
            0,
            {
                "18": "26400.00",
                "20": "9847.20",
                "22": "5943.38",
                "25": "7947.81",
                "27": "1589.56",
                "28": "4353.82",
            },
        ),
        # Line 20 is 23.9% of 26,400.00, 6,309.60, over line 21 (3,808.23). Line 25 is 29,735.00
        # less 22,007.75 = 7,727.25; line 27 is 1,545.45; line 28 is 2,262.78.
        (
            1,
            {
                "18": "26400.00",
                "20": "6309.60",
                "22": "3808.23",
                "25": "7727.25",
                "27": "1545.45",
                "28": "2262.78",
            },
        ),
    ],
)
def test_the_eligible_spouse_columns_match_the_printed_form(
    take_home_service: TakeHomeService, dependant: int, expected: dict[str, str]
) -> None:
    sheet = schedule_6(take_home_service, "30000", dependant, 1)

    assert {line: figure(sheet, line) for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


def test_a_partner_with_working_income_moves_the_benefit_to_family_income(
    take_home_service: TakeHomeService,
) -> None:
    # A $20,000 salary (net income 19,835.00), an eligible spouse, and a partner with working and
    # net income of 28,000. Line 14: the lesser of your line 5 (20,000) and line 12 (19,835),
    # 19,835, held to the 16,386 maximum. Line 13: 19,835 + 28,000 = 47,835; line 15: 47,835 -
    # 16,386 = 31,449; line 25: 31,449 - 21,787.19 = 9,661.81; line 27: 20% = 1,932.36; line 28:
    # 5,943.38 - 1,932.36 = 4,011.02.
    sheet = schedule_6(take_home_service, "20000", None, 1, "28000")

    assert sheet.get(quebec_kinds().kind("ca-qc/cwb_secondary_earner_exemption")).value == D(
        "16386.00"
    )
    assert figure(sheet, "25") == D("9661.81")
    assert figure(sheet, "27") == D("1932.36")
    assert figure(sheet, "28") == D("4011.02")


def test_a_partner_is_ignored_without_an_eligible_spouse(
    take_home_service: TakeHomeService,
) -> None:
    # Column 2 is completed only with an eligible spouse ("If not, complete column 1 only"), so the
    # single-filer figures at a $20,000 salary stand: line 15 is 19,835.00, above the 14,170.05
    # threshold by line 25's 5,664.95, and line 28 is 3,812.06 less 20% of that, 2,679.07.
    sheet = schedule_6(take_home_service, "20000", None, 0, "28000")

    assert figure(sheet, "25") == D("5664.95")
    assert figure(sheet, "28") == D("2679.07")


@pytest.mark.parametrize(
    ("line_38101", "expected"),
    [
        # Line 17: $3,600 with an eligible spouse, $2,400 without. A spouse or common-law partner
        # who is not an eligible spouse (line 38101 answered no) gives the second; a blank line
        # 38101 follows the T1 answer.
        (0, "2400.00"),
        (1, "3600.00"),
        (None, "3600.00"),
    ],
)
def test_line_38101_decides_the_base_amount_of_a_filer_with_a_spouse(
    take_home_service: TakeHomeService, line_38101: int | None, expected: str
) -> None:
    sheet = schedule_6(take_home_service, "20000", spouse=1, line_38101=line_38101)

    assert figure(sheet, "17") == D(expected)


@pytest.mark.parametrize(
    ("partner_died", "expected"),
    [
        # Line 17: $3,600 with an eligible spouse, $2,400 without. A partner who died on or before
        # June 30 is not an eligible spouse.
        (1, "2400.00"),
        (0, "3600.00"),
        (None, "3600.00"),
    ],
)
def test_a_partner_who_died_on_or_before_june_30_decides_the_base_amount(
    take_home_service: TakeHomeService, partner_died: int | None, expected: str
) -> None:
    sheet = schedule_6(take_home_service, "20000", spouse=1, partner_died=partner_died)

    assert figure(sheet, "17") == D(expected)


@pytest.mark.parametrize(
    "condition",
    ["ca-qc/cwb_partner_confined_90_days", "ca-qc/cwb_partner_separate_and_apart_90_days"],
)
def test_a_partner_who_fails_a_printed_condition_decides_the_base_amount(
    take_home_service: TakeHomeService, condition: str
) -> None:
    # Line 17: $2,400 without an eligible spouse.
    sheet = schedule_6(take_home_service, "20000", spouse=1, failed_condition=condition)

    assert figure(sheet, "17") == D("2400.00")


@pytest.mark.parametrize(
    "condition",
    [
        "ca-qc/cwb_filer_not_resident_throughout_year",
        "ca-qc/cwb_filer_full_time_student_more_than_13_weeks",
        "ca-qc/cwb_filer_confined_90_days",
        "ca-qc/cwb_filer_exempt_from_income_tax",
        "ca-qc/cwb_filer_died_on_or_before_june_30",
    ],
)
def test_a_filer_who_fails_a_printed_condition_has_no_benefit(
    take_home_service: TakeHomeService, condition: str
) -> None:
    # Without the answer a $20,000 salary gives a benefit (see the line 28 test above).
    sheet = schedule_6(take_home_service, "20000", failed_condition=condition)

    assert figure(sheet, "28") == D("0.00")


@pytest.mark.parametrize(
    "condition",
    [
        "ca-qc/cwb_dependant_eligible_for_cwb",
        "ca-qc/cwb_dependant_not_living_with_you_on_december_31",
    ],
)
def test_a_dependant_who_fails_a_printed_condition_takes_the_no_dependant_figures(
    take_home_service: TakeHomeService, condition: str
) -> None:
    sheet = schedule_6(take_home_service, "20000", 1, failed_condition=condition)

    assert {line: figure(sheet, line) for line in ("19", "21", "24")} == {
        "19": D("0.373"),
        "21": D("3812.06"),
        "24": D("14170.05"),
    }


@pytest.mark.parametrize(("dependant", "has_benefit"), [(None, False), (1, True)])
def test_a_full_time_student_has_the_benefit_only_with_an_eligible_dependant(
    take_home_service: TakeHomeService, dependant: int | None, has_benefit: bool
) -> None:
    student = "ca-qc/cwb_filer_full_time_student_more_than_13_weeks"

    sheet = schedule_6(take_home_service, "20000", dependant=dependant, failed_condition=student)

    assert (figure(sheet, "28") > D("0.00")) is has_benefit


def test_an_eligible_dependant_does_not_excuse_another_failed_condition(
    take_home_service: TakeHomeService,
) -> None:
    sheet = schedule_6(
        take_home_service,
        "20000",
        dependant=1,
        failed_condition="ca-qc/cwb_filer_confined_90_days",
    )

    assert figure(sheet, "28") == D("0.00")
