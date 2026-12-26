"""Schedule SK(S2) (2025, amounts transferred from a spouse or common-law partner) and SK428 line
41, through the real engine, from typed partner figures.

Form text (CRA 5008-s2-25e.txt, Schedule SK(S2)): "You can claim these amounts if you are eligible
to claim the equivalent federal amounts on your federal Schedule 2."; "Age amount (if your spouse or
common-law partner was born in 1960 or earlier)" (line 2); "Add lines 1 to 5." (line 6); "Enter the
amount from line 26000 of their return on line 7 if it is $53,463 or less. If it is more than
$53,463, enter the result of the following calculation: Amount from line 8 of their Form SK428
divided by 10.5%" (line 7); "Add lines 8 to 10." (line 11); "Line 7 minus line 11 (if negative,
enter 0)" (line 12); "Line 6 minus line 12 (if negative, enter 0)" (line 13). SK428 line 41:
"Amounts transferred from your spouse or common-law partner (attach Schedule SK(S2))".

Hand-computed. Lower-income partner (born 1950): line 6 is 500.25 + 1,234.50 + 800.10 + 750.25 +
1,500.75 = 4,785.85; line 7 is their 4,000.00 (under 53,463); line 11 is 1,200.10 + 800.20 + 450.30
= 2,450.60; line 12 is 1,549.40; line 13 is 3,236.45. Higher-income partner (their SK428 line 8 of
6,000.00): line 7 is 6,000.00 / 0.105 = 57,142.86 (to the cent), with line 11 of 54,000.00 line 12
is 3,142.86 and line 13 is 1,642.99.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_sk.catalog as sk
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
SASKATCHEWAN = JurisdictionCode("CA-SK")
LOW = {
    "dependent_children_amount_line_1": "500.25",
    "age_amount_line_2_input": "1234.50",
    "senior_supplementary_amount_line_3": "800.10",
    "pension_income_amount_line_4": "750.25",
    "disability_amount_line_5": "1500.75",
    "spouse_taxable_income_line_7_input": "4000.00",
    "line_8_input": "1200.10",
    "line_9_input": "800.20",
    "line_10_input": "450.30",
}
HIGH = {
    **LOW,
    "spouse_taxable_income_line_7_input": "80000.00",
    "spouse_tax_line_7_input": "6000.00",
    "line_8_input": "50000.00",
    "line_9_input": "3000.00",
    "line_10_input": "1000.00",
}


def _compute(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> dict[str, tuple[Worksheet, ...]]:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(sk, f"SK428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    if not_separated is not None:
        artifacts.append(Artifact(SPOUSE_NOT_SEPARATED_90_DAYS, not_separated))
    return build_tax_computation().compute(
        TaxCalculationRequest(SASKATCHEWAN, 2025, tuple(artifacts))
    )


def _s2(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> Worksheet:
    (sheet,) = _compute(figures, partner_birth_year, not_separated)["ca-sk/sk428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"6": "4785.85", "7": "4000.00", "11": "2450.60", "12": "1549.40", "13": "3236.45"}),
        (
            HIGH,
            {"6": "4785.85", "7": "57142.86", "11": "54000.00", "12": "3142.86", "13": "1642.99"},
        ),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"6": "0.00", "7": "0.00", "11": "0.00", "12": "0.00", "13": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "6": sk.SK428_S2_TRANSFERABLE_AMOUNTS_LINE_6,
        "7": sk.SK428_S2_SPOUSE_INCOME_LINE_7,
        "11": sk.SK428_S2_DEDUCTIONS_LINE_11,
        "12": sk.SK428_S2_ADJUSTED_INCOME_LINE_12,
        "13": sk.SK428_S2_AMOUNTS_TRANSFERRED_LINE_13,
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

    assert sheet.get(sk.SK428_S2_AGE_AMOUNT_LINE_2).value == D(line_2)


@pytest.mark.parametrize(
    ("not_separated", "line_13"), [(None, "3236.45"), (1, "3236.45"), (0, "0.00")]
)
def test_a_filer_separated_for_90_days_or_more_cannot_transfer_any_unused_amounts(
    not_separated: int | None, line_13: str
) -> None:
    sheet = _s2(LOW, not_separated=not_separated)

    assert sheet.get(sk.SK428_S2_AMOUNTS_TRANSFERRED_LINE_13).value == D(line_13)


def test_sk428_line_41_is_line_13_and_lowers_the_saskatchewan_tax() -> None:
    worksheets = _compute(LOW)
    (credits,) = worksheets["ca-sk/sk428_credits"]
    (without,) = _compute({})["ca-sk/sk428_credits"]
    (tax,) = worksheets["ca-sk/sk428"]
    (tax_without,) = _compute({})["ca-sk/sk428"]

    assert credits.get(sk.SK428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_41).value == D("3236.45")
    line_42 = credits.get(sk.SK428_CREDITS_SUBTOTAL_LINE_42).value
    assert line_42 - without.get(sk.SK428_CREDITS_SUBTOTAL_LINE_42).value == D("3236.45")
    assert tax.get(sk.SK428_SASKATCHEWAN_TAX_LINE_82).value < (
        tax_without.get(sk.SK428_SASKATCHEWAN_TAX_LINE_82).value
    )


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule SK(S2): Provincial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "pension_income_amount_line_4": "1000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 53,463 with their line 8 left out: the transfer must not be claimed in full.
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
    with pytest.raises(SubCentAmountError, match="disability_amount_line_5"):
        _s2({**LOW, "disability_amount_line_5": "1500.005"})
