"""The federal amounts transferred from a spouse or common-law partner (Schedule 2, T1 line 105 and
line 32600) end to end.

Ontario, 2025, the real manifest. Schedule 2 (CRA 5000-s2-25e) takes the figures from the spouse's
own return as inputs and works out line 13; T1 line 105 copies it, line 106 adds it to lines 101 and
102, and line 33500 and so the credit at 14.5% carry it into the federal tax.

Form text (Schedule 2): "Age amount (if your spouse or common-law partner was born in 1960 or
earlier)" (line 1); "Add lines 1 to 5." (line 6); "Enter the amount from line 26000 of their
return on line 7 if it is $57,375 or less. If it is more than $57,375, enter the result of the
following calculation: amount from line 76 of their return divided by 14.5%" (line 7); "Add lines 8
to 10." (line 11); "Line 7 minus line 11 (if negative, enter 0)" (line 12); "Line 6 minus line
12 (if negative, enter 0)" (line 13).

Hand-computed. Lower-income partner (born 1950): line 6 is 1,234.50 + 500.25 + 800.25 + 1,500.75 +
300.00 = 4,335.75; line 7 is their 4,000.00 (under 57,375); line 11 is 1,200.10 + 800.20 + 450.30 =
2,450.60; line 12 is 1,549.40; line 13 is 2,786.35. At a $70,000 salary line 106 is 21,969.23
without a transfer and 21,969.23 + 2,786.35 = 24,755.58 with it; the extra credit is 2,786.35 x
14.5% = 404.02, so the total payable falls from 11,497.09 to 11,093.07. Higher-income partner
(their line 76 of 10,000.00): line 7 is 10,000.00 / 0.145 = 68,965.52 (to the cent), line 12 is
66,514.92 and line 13 is 0.00. A partner born in 1960 with no income and an age amount of 9,028.00
has line 13 of 9,028.00 and takes 9,028.00 x 14.5% = 1,309.06 off the total payable.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError, SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.non_refundable_credits import (
    AMOUNTS_TRANSFERRED_FROM_SPOUSE,
    SCHEDULE_2_AGE_AMOUNT_LINE_1,
    SCHEDULE_2_AMOUNTS_TRANSFERRED_LINE_13,
    SPOUSE_ADJUSTED_TAXABLE_INCOME,
    SPOUSE_CREDITS_USED,
    SPOUSE_INCOME_FOR_TRANSFER,
    SPOUSE_TRANSFERABLE_AMOUNTS,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import PARTNER_BIRTH_YEAR
from tax_engine.registrations import artifact_kinds

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
LOW = {
    "spouse_return_age_amount": "1234.50",
    "spouse_return_infirm_children_amount": "500.25",
    "spouse_return_pension_income_amount": "800.25",
    "spouse_return_disability_amount": "1500.75",
    "spouse_designated_tuition": "300.00",
    "spouse_return_taxable_income": "4000.00",
    "spouse_return_basic_personal_amount": "1200.10",
    "spouse_return_line_96": "800.20",
    "spouse_return_federal_tuition_amount": "450.30",
}
HIGH = {
    **LOW,
    "spouse_return_taxable_income": "69335.00",
    "spouse_return_federal_basic_tax": "10000.00",
}
KINDS = {
    "6": SPOUSE_TRANSFERABLE_AMOUNTS,
    "7": SPOUSE_INCOME_FOR_TRANSFER,
    "11": SPOUSE_CREDITS_USED,
    "12": SPOUSE_ADJUSTED_TAXABLE_INCOME,
    "13": SCHEDULE_2_AMOUNTS_TRANSFERRED_LINE_13,
}


def _compute(
    figures: dict[str, str], partner_birth_year: int | None = 1950, salary: str = "70000"
) -> TaxCalculationResult:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    given += [Artifact(kinds.kind(f"ca/{name}"), D(value)) for name, value in figures.items()]
    if partner_birth_year is not None:
        given.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    return build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


def _s2(figures: dict[str, str], partner_birth_year: int | None = 1950) -> Any:
    (sheet,) = _compute(figures, partner_birth_year)["ca/schedule_2"]
    return sheet


def _t1(result: TaxCalculationResult) -> Any:
    (sheet,) = result["ca/t1_tax_and_credits"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"6": "4335.75", "7": "4000.00", "11": "2450.60", "12": "1549.40", "13": "2786.35"}),
        (HIGH, {"6": "4335.75", "7": "68965.52", "11": "2450.60", "12": "66514.92", "13": "0.00"}),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"6": "0.00", "7": "0.00", "11": "0.00", "12": "0.00", "13": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    sheet = _s2(figures)

    assert {line: sheet.get(KINDS[line]).value for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


@pytest.mark.parametrize(
    ("partner_birth_year", "line_1"),
    [(1960, "1234.50"), (1961, "0.00"), (None, "0.00")],
)
def test_line_1_counts_the_age_amount_only_for_a_partner_born_in_1960_or_earlier(
    partner_birth_year: int | None, line_1: str
) -> None:
    sheet = _s2(LOW, partner_birth_year)

    assert sheet.get(SCHEDULE_2_AGE_AMOUNT_LINE_1).value == D(line_1)


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule 2: Federal Amounts Transferred from your Spouse or Common-Law Partner"
    )


@pytest.mark.parametrize(
    ("figures", "line_105", "line_106", "total_payable"),
    [
        ({}, "0.00", "21969.23", "11497.09"),
        (LOW, "2786.35", "24755.58", "11093.07"),
        (HIGH, "0.00", "21969.23", "11497.09"),
    ],
)
def test_t1_line_105_is_line_13_and_line_106_adds_it(
    figures: dict[str, str], line_105: str, line_106: str, total_payable: str
) -> None:
    sheet = _t1(_compute(figures))
    kinds = artifact_kinds()

    assert sheet.get(AMOUNTS_TRANSFERRED_FROM_SPOUSE).value == D(line_105)
    assert sheet.get(kinds.kind("ca/credit_amounts_line_106")).value == D(line_106)
    assert sheet.get(kinds.kind("ca/total_payable")).value == D(total_payable)


def test_a_partner_born_in_1960_with_no_income_takes_14_5_percent_of_the_age_amount_off() -> None:
    figures = {"spouse_return_age_amount": "9028.00", "spouse_return_taxable_income": "0.00"}
    figures |= {f"spouse_return_{n}": "0" for n in ("basic_personal_amount", "line_96")}
    figures["spouse_return_federal_tuition_amount"] = "0"
    kinds = artifact_kinds()
    without = _t1(_compute({}, 1960, "60000")).get(kinds.kind("ca/total_payable")).value

    result = _compute(figures, 1960, "60000")

    assert _t1(result).get(AMOUNTS_TRANSFERRED_FROM_SPOUSE).value == D("9028.00")
    assert without - _t1(result).get(kinds.kind("ca/total_payable")).value == D("1309.06")


@pytest.mark.parametrize(("answer", "line_13"), [(None, "2786.35"), (1, "2786.35"), (0, "0.00")])
def test_a_filer_separated_for_90_days_or_more_gets_no_transfer(
    answer: int | None, line_13: str
) -> None:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    given += [Artifact(kinds.kind(f"ca/{name}"), D(value)) for name, value in LOW.items()]
    given.append(Artifact(PARTNER_BIRTH_YEAR, 1950))
    if answer is not None:
        given.append(Artifact(kinds.kind("ca/spouse_not_separated_90_days"), answer))
    result = build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))

    (sheet,) = result["ca/schedule_2"]
    assert sheet.get(SCHEDULE_2_AMOUNTS_TRANSFERRED_LINE_13).value == D(line_13)


def test_an_answer_above_one_to_the_separation_question_is_refused() -> None:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        Artifact(kinds.kind("ca/spouse_not_separated_90_days"), 2),
    ]
    with pytest.raises(InputAboveBoundError):
        build_tax_computation().compute(TaxCalculationRequest(ONTARIO, 2025, tuple(given)))


def test_a_tuition_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "spouse_designated_tuition": "5000.01"})


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "spouse_return_pension_income_amount": "2000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 57,375 with their line 76 left out: the transfer must not be claimed in full.
        {"spouse_return_federal_basic_tax": None, "spouse_return_taxable_income": "70000.00"},
        # A transfer claimed with neither figure of line 7 given.
        {"spouse_return_taxable_income": None},
        # A transfer claimed with line 9 left blank.
        {"spouse_return_line_96": None},
    ],
)
def test_a_transfer_claimed_without_the_figures_the_form_needs_is_refused(
    left_out: dict[str, str | None],
) -> None:
    figures = {k: v for k, v in {**LOW, **left_out}.items() if v is not None}

    with pytest.raises(BlankNotAllowedError):
        _s2(figures)


def test_a_fraction_of_a_cent_in_a_partner_figure_is_refused() -> None:
    with pytest.raises(SubCentAmountError, match="disability_amount"):
        _s2({**LOW, "spouse_return_disability_amount": "1500.005"})
