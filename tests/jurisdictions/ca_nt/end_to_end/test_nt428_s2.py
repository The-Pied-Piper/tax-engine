"""Schedule NT(S2) (2025, amounts transferred from a spouse or common-law partner) and NT428 line
35, through the real engine, from typed partner figures.

Form text (CRA 5012-s2-25e.txt, Schedule NT(S2)): "You can claim these amounts if you are eligible
to claim the equivalent federal amounts on your federal Schedule 2."; "Age amount (if your spouse or
common-law partner was born in 1960 or earlier)" (line 1); "Add lines 1 to 4." (line 5); "Enter the
amount from line 26000 of their return on line 6 if it is $51,964 or less. If it is more than
$51,964, enter the result of the following calculation: Amount from line 8 of their Form NT428
divided by 5.9%" (line 6); "Add lines 7 to 9." (line 10); "Line 6 minus line 10 (if negative, enter
0)" (line 11); "Line 5 minus line 11 (if negative, enter 0)" (line 12). NT428 line 35: "Amounts
transferred from your spouse or common-law partner (attach Schedule NT(S2))".

Hand-computed. Lower-income partner (born 1950): line 5 is 1,234.50 + 800.25 + 1,500.75 + 300.00 =
3,835.50; line 6 is their 4,000.00 (under 51,964); line 10 is 1,200.10 + 800.20 + 450.30 =
2,450.60; line 11 is 1,549.40; line 12 is 2,286.10. Higher-income partner (their NT428 line 8 of
4,000.00, line 26000 of 70,000.00): line 6 is 4,000.00 / 0.059 = 67,796.61 (to the cent), with line
10 of 67,300.00 line 11 is 496.61 and line 12 is 3,338.89.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nt.catalog as nt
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
NORTHWEST_TERRITORIES = JurisdictionCode("CA-NT")
LOW = {
    "age_amount_line_1_input": "1234.50",
    "pension_income_amount_line_2": "800.25",
    "disability_amount_line_3": "1500.75",
    "tuition_amount_line_4": "300.00",
    "spouse_taxable_income_line_6_input": "4000.00",
    "line_7_input": "1200.10",
    "line_8_input": "800.20",
    "line_9_input": "450.30",
}
HIGH = {
    **LOW,
    "spouse_taxable_income_line_6_input": "70000.00",
    "spouse_tax_line_6_input": "4000.00",
    "line_7_input": "65000.00",
    "line_8_input": "1500.00",
    "line_9_input": "800.00",
}


def _compute(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> dict[str, tuple[Worksheet, ...]]:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(nt, f"NT428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    if not_separated is not None:
        artifacts.append(Artifact(SPOUSE_NOT_SEPARATED_90_DAYS, not_separated))
    return build_tax_computation().compute(
        TaxCalculationRequest(NORTHWEST_TERRITORIES, 2025, tuple(artifacts))
    )


def _s2(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> Worksheet:
    (sheet,) = _compute(figures, partner_birth_year, not_separated)["ca-nt/nt428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"5": "3835.50", "6": "4000.00", "10": "2450.60", "11": "1549.40", "12": "2286.10"}),
        (
            HIGH,
            {"5": "3835.50", "6": "67796.61", "10": "67300.00", "11": "496.61", "12": "3338.89"},
        ),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"5": "0.00", "6": "0.00", "10": "0.00", "11": "0.00", "12": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "5": nt.NT428_S2_TRANSFERABLE_AMOUNTS_LINE_5,
        "6": nt.NT428_S2_SPOUSE_INCOME_LINE_6,
        "10": nt.NT428_S2_DEDUCTIONS_LINE_10,
        "11": nt.NT428_S2_ADJUSTED_INCOME_LINE_11,
        "12": nt.NT428_S2_AMOUNTS_TRANSFERRED_LINE_12,
    }
    sheet = _s2(figures)

    assert {line: sheet.get(kinds[line]).value for line in expected} == {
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

    assert sheet.get(nt.NT428_S2_AGE_AMOUNT_LINE_1).value == D(line_1)


@pytest.mark.parametrize(
    ("not_separated", "line_12"), [(None, "2286.10"), (1, "2286.10"), (0, "0.00")]
)
def test_a_filer_separated_for_90_days_or_more_cannot_transfer_any_unused_amounts(
    not_separated: int | None, line_12: str
) -> None:
    sheet = _s2(LOW, not_separated=not_separated)

    assert sheet.get(nt.NT428_S2_AMOUNTS_TRANSFERRED_LINE_12).value == D(line_12)


def test_nt428_line_35_is_line_12_and_lowers_the_northwest_territories_tax() -> None:
    worksheets = _compute(LOW)
    (credits,) = worksheets["ca-nt/nt428_credits"]
    (without,) = _compute({})["ca-nt/nt428_credits"]
    (tax,) = worksheets["ca-nt/nt428"]
    (tax_without,) = _compute({})["ca-nt/nt428"]

    assert credits.get(nt.NT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_35).value == D("2286.10")
    line_36 = credits.get(nt.NT428_CREDITS_SUBTOTAL_LINE_36).value
    assert line_36 - without.get(nt.NT428_CREDITS_SUBTOTAL_LINE_36).value == D("2286.10")
    assert tax.get(nt.NT428_NORTHWEST_TERRITORIES_TAX_LINE_66).value < (
        tax_without.get(nt.NT428_NORTHWEST_TERRITORIES_TAX_LINE_66).value
    )


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule NT(S2): Territorial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "pension_income_amount_line_2": "1000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 51,964 with their line 8 left out: the transfer must not be claimed in full.
        {"spouse_tax_line_6_input": None, "spouse_taxable_income_line_6_input": "70000.00"},
        # A transfer claimed with neither figure of line 6 given.
        {"spouse_taxable_income_line_6_input": None},
        # A transfer claimed with line 7 left blank.
        {"line_7_input": None},
    ],
)
def test_a_transfer_claimed_without_the_figures_the_form_needs_is_refused(
    left_out: dict[str, str | None],
) -> None:
    figures = {k: v for k, v in {**LOW, **left_out}.items() if v is not None}

    with pytest.raises(BlankNotAllowedError):
        _s2(figures)


def test_a_fraction_of_a_cent_in_a_partner_figure_is_refused() -> None:
    with pytest.raises(SubCentAmountError, match="disability_amount_line_3"):
        _s2({**LOW, "disability_amount_line_3": "1500.005"})
