"""Schedule PE(S2) (2025, amounts transferred from a spouse or common-law partner) and PE428 line
38, through the real engine, from typed partner figures.

Form text (CRA 5002-s2-25e.txt, Schedule PE(S2)): "You can claim these amounts if you are eligible
to claim the equivalent federal amounts on your federal Schedule 2."; "Age amount (if your spouse or
common-law partner was born in 1960 or earlier)" (line 1); "Add lines 1 to 4." (line 5); "Enter the
amount from line 26000 of their return on line 6 if it is $33,328 or less. If it is more than
$33,328, enter the result of the following calculation: Amount from line 8 of their Form PE428
divided by 9.5%" (line 6); "Add lines 7 to 9." (line 10); "Line 6 minus line 10 (if negative, enter
0)" (line 11); "Line 5 minus line 11 (if negative, enter 0)" (line 12). PE428 line 38: "Amounts
transferred from your spouse or common-law partner (attach Schedule PE(S2))".

Hand-computed. Lower-income partner (born 1950): line 5 is 1,234.50 + 800.25 + 1,500.75 + 300.00 =
3,835.50; line 6 is their 4,000.00 (under 33,328); line 10 is 1,200.10 + 800.20 + 450.30 =
2,450.60; line 11 is 1,549.40; line 12 is 2,286.10. Higher-income partner (their PE428 line 8 of
3,000.00): line 6 is 3,000.00 / 0.095 = 31,578.95 (to the cent), with line 10 of 28,000.00 line 11
is 3,578.95 and line 12 is 256.55.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_pe.catalog as pe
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
PRINCE_EDWARD_ISLAND = JurisdictionCode("CA-PE")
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
    "spouse_taxable_income_line_6_input": "40000.00",
    "spouse_tax_line_6_input": "3000.00",
    "line_7_input": "25000.00",
    "line_8_input": "2000.00",
    "line_9_input": "1000.00",
}


def _compute(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> dict[str, tuple[Worksheet, ...]]:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(pe, f"PE428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    if not_separated is not None:
        artifacts.append(Artifact(SPOUSE_NOT_SEPARATED_90_DAYS, not_separated))
    return build_tax_computation().compute(
        TaxCalculationRequest(PRINCE_EDWARD_ISLAND, 2025, tuple(artifacts))
    )


def _s2(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> Worksheet:
    (sheet,) = _compute(figures, partner_birth_year, not_separated)["ca-pe/pe428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"5": "3835.50", "6": "4000.00", "10": "2450.60", "11": "1549.40", "12": "2286.10"}),
        (
            HIGH,
            {"5": "3835.50", "6": "31578.95", "10": "28000.00", "11": "3578.95", "12": "256.55"},
        ),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"5": "0.00", "6": "0.00", "10": "0.00", "11": "0.00", "12": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "5": pe.PE428_S2_TRANSFERABLE_AMOUNTS_LINE_5,
        "6": pe.PE428_S2_SPOUSE_INCOME_LINE_6,
        "10": pe.PE428_S2_DEDUCTIONS_LINE_10,
        "11": pe.PE428_S2_ADJUSTED_INCOME_LINE_11,
        "12": pe.PE428_S2_AMOUNTS_TRANSFERRED_LINE_12,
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

    assert sheet.get(pe.PE428_S2_AGE_AMOUNT_LINE_1).value == D(line_1)


@pytest.mark.parametrize(
    ("not_separated", "line_12"), [(None, "2286.10"), (1, "2286.10"), (0, "0.00")]
)
def test_a_filer_separated_for_90_days_or_more_cannot_transfer_any_unused_amounts(
    not_separated: int | None, line_12: str
) -> None:
    sheet = _s2(LOW, not_separated=not_separated)

    assert sheet.get(pe.PE428_S2_AMOUNTS_TRANSFERRED_LINE_12).value == D(line_12)


def test_pe428_line_38_is_line_12_and_lowers_the_prince_edward_island_tax() -> None:
    worksheets = _compute(LOW)
    (credits,) = worksheets["ca-pe/pe428"]
    (without,) = _compute({})["ca-pe/pe428"]

    assert credits.get(pe.PE428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_38).value == D(
        "2286.10"
    )
    line_39 = credits.get(pe.PE428_CREDITS_SUBTOTAL_LINE_39).value
    assert line_39 - without.get(pe.PE428_CREDITS_SUBTOTAL_LINE_39).value == D("2286.10")
    assert credits.get(pe.PE428_PRINCE_EDWARD_ISLAND_TAX_LINE_97).value < (
        without.get(pe.PE428_PRINCE_EDWARD_ISLAND_TAX_LINE_97).value
    )


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule PE(S2): Provincial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "pension_income_amount_line_2": "1000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 33,328 with their line 8 left out: the transfer must not be claimed in full.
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
