"""Schedule NU(S2) (2025, territorial amounts transferred from a spouse or common-law partner) and
NU428 line 36, through the real engine, from typed partner figures.

Form text (CRA 5014-s2-25e.txt, Schedule NU(S2)): "Amount for young children less than 6 years of
age" (line 1); "Age amount (if your spouse or common-law partner was born in 1960 or earlier)"
(line 2); "Add lines 1 to 5." (line 6); "Enter the amount from line 26000 of their return on
line 7 if it is $54,707 or less. If it is more than $54,707, enter the result of the following
calculation: Line 7: Amount from line 8 of their Form NU428 divided by 4%"; "Add lines 8 to 10."
(line 11); "Line 7 minus line 11 (if negative, enter 0)" (line 12); "Line 6 minus line 12 (if
negative, enter 0)" (line 13). NU428 line 36: "Amounts transferred from your spouse or common-law
partner (attach Schedule NU(S2))".

Hand-computed. Lower-income partner (born 1950): line 6 is 1,000.00 + 1,234.50 + 800.25 + 1,500.75 +
300.00 = 4,835.50; line 7 is their 4,000.00 (under 54,707); line 11 is 1,200.10 + 800.20 + 450.30 =
2,450.60; line 12 is 1,549.40; line 13 is 3,286.10. Higher-income partner (their NU428 line 8 of
2,500.00): line 7 is 2,500.00 / 0.04 = 62,500.00, line 11 is 19,274.00 + 800.20 + 450.30 =
20,524.50, line 12 is 41,975.50 and line 13 is 0.00. A transfer of 3,286.10 is a credit of 4% on
NU428 line 47: 3,286.10 x 0.04 = 131.44 (to the cent) off the Nunavut tax.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nu.catalog as nu
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError, SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.non_refundable_credits import SPOUSE_NOT_SEPARATED_90_DAYS
from tax_engine.jurisdictions.ca.catalog.personal_amounts import PARTNER_BIRTH_YEAR

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")
LOW = {
    "young_children_amount_line_1": "1000.00",
    "age_amount_line_2_input": "1234.50",
    "pension_income_amount_line_3_input": "800.25",
    "disability_amount_line_4": "1500.75",
    "tuition_amount_line_5": "300.00",
    "spouse_taxable_income_line_7_input": "4000.00",
    "line_8_input": "1200.10",
    "line_9_input": "800.20",
    "line_10_input": "450.30",
}
HIGH = {
    **LOW,
    "spouse_taxable_income_line_7_input": "70000.00",
    "spouse_tax_line_7_input": "2500.00",
    "line_8_input": "19274.00",
}


def _compute(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> dict[str, tuple[Worksheet, ...]]:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(nu, f"NU428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    if not_separated is not None:
        artifacts.append(Artifact(SPOUSE_NOT_SEPARATED_90_DAYS, not_separated))
    return build_tax_computation().compute(TaxCalculationRequest(NUNAVUT, 2025, tuple(artifacts)))


def _s2(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> Worksheet:
    (sheet,) = _compute(figures, partner_birth_year, not_separated)["ca-nu/nu428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"6": "4835.50", "7": "4000.00", "11": "2450.60", "12": "1549.40", "13": "3286.10"}),
        (HIGH, {"6": "4835.50", "7": "62500.00", "11": "20524.50", "12": "41975.50", "13": "0.00"}),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"6": "0.00", "7": "0.00", "11": "0.00", "12": "0.00", "13": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "6": nu.NU428_S2_TRANSFERABLE_AMOUNTS_LINE_6,
        "7": nu.NU428_S2_SPOUSE_INCOME_LINE_7,
        "11": nu.NU428_S2_DEDUCTIONS_LINE_11,
        "12": nu.NU428_S2_ADJUSTED_INCOME_LINE_12,
        "13": nu.NU428_S2_AMOUNTS_TRANSFERRED_LINE_13,
    }
    sheet = _s2(figures)

    assert {line: sheet.get(kinds[line]).value for line in expected} == {
        line: D(value) for line, value in expected.items()
    }


@pytest.mark.parametrize(
    ("partner_birth_year", "line_2"),
    [(1960, "1234.50"), (1961, "0.00"), (None, "0.00")],
)
def test_line_2_counts_the_age_amount_only_for_a_partner_born_in_1960_or_earlier(
    partner_birth_year: int | None, line_2: str
) -> None:
    sheet = _s2(LOW, partner_birth_year)

    assert sheet.get(nu.NU428_S2_AGE_AMOUNT_LINE_2).value == D(line_2)


@pytest.mark.parametrize(
    ("tax_year", "income", "line_7"),
    [
        (2025, "54707.00", "54707.00"),
        (2025, "54707.01", "50000.00"),
        (2026, "55801.00", "55801.00"),
        (2026, "55801.01", "50000.00"),
    ],
)
def test_line_7_switches_to_line_8_over_4_percent_just_above_the_printed_limit(
    tax_year: int, income: str, line_7: str
) -> None:
    figures = {
        **LOW,
        "spouse_taxable_income_line_7_input": income,
        "spouse_tax_line_7_input": "2000",
    }
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(nu, f"NU428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, tax_year, tuple(artifacts))
    )
    (sheet,) = worksheets["ca-nu/nu428_s2"]

    assert sheet.get(nu.NU428_S2_SPOUSE_INCOME_LINE_7).value == D(line_7)


def test_a_filer_separated_for_90_days_including_december_31_claims_nothing() -> None:
    assert _s2(LOW, not_separated=0).get(nu.NU428_S2_AMOUNTS_TRANSFERRED_LINE_13).value == D("0.00")
    assert _s2(LOW, not_separated=1).get(nu.NU428_S2_AMOUNTS_TRANSFERRED_LINE_13).value == D(
        "3286.10"
    )


def test_nu428_line_36_is_line_13_and_takes_4_percent_off_the_nunavut_tax() -> None:
    worksheets = _compute(LOW)
    without = _compute({})
    (credits,) = worksheets["ca-nu/nu428_credits"]
    (tax,) = worksheets["ca-nu/nu428"]
    (tax_without,) = without["ca-nu/nu428"]

    assert credits.get(nu.NU428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_36).value == D("3286.10")
    assert tax_without.get(nu.NU428_NUNAVUT_TAX_LINE_66).value - tax.get(
        nu.NU428_NUNAVUT_TAX_LINE_66
    ).value == D("131.44")


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule NU(S2): Territorial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "pension_income_amount_line_3_input": "2000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 54,707 with their line 8 left out: the transfer must not be claimed in full.
        {"spouse_tax_line_7_input": None, "spouse_taxable_income_line_7_input": "70000.00"},
        # A transfer claimed with neither figure of line 7 given.
        {"spouse_taxable_income_line_7_input": None},
        # A transfer claimed with line 8 left blank.
        {"line_8_input": None},
    ],
)
def test_a_transfer_claimed_without_the_figures_the_form_needs_is_refused(
    left_out: dict[str, str | None],
) -> None:
    figures = {k: v for k, v in {**LOW, **left_out}.items() if v is not None}

    with pytest.raises(BlankNotAllowedError):
        _s2(figures)


def test_a_fraction_of_a_cent_in_a_partner_figure_is_refused() -> None:
    with pytest.raises(SubCentAmountError, match="disability_amount_line_4"):
        _s2({**LOW, "disability_amount_line_4": "1500.005"})
