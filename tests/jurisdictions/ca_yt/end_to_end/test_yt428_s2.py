"""Schedule YT(S2) (2025, territorial amounts transferred from a spouse or common-law partner) and
YT428 line 33, through the real engine, from typed partner figures.

Form text (CRA 5011-s2-25e.txt, Schedule YT(S2)): "Age amount (if your spouse or common-law partner
was born in 1960 or earlier)" (line 1); "Add lines 1 to 5." (line 6); "Enter the amount from line
26000 of their return on line 7 if it is $57,375 or less. If it is more than $57,375, enter the
result of the following calculation: Amount from line 8 of their Form YT428 divided by 6.4%" (line
7); "Add lines 8 to 10." (line 11); "Line 7 minus line 11 (if negative, enter 0)" (line 12); "Line 6
minus line 12 (if negative, enter 0)" (line 13). "You can claim these amounts if you are eligible
to claim the equivalent federal amounts on your federal Schedule 2." YT428 line 33: "Amounts
transferred from your spouse or common-law partner (attach Schedule YT(S2))".

Hand-computed. Lower-income partner (born 1950): line 6 is 1,234.50 + 400.00 + 800.25 + 1,500.75 +
300.00 = 4,235.50; line 7 is their 4,000.00 (under 57,375); line 11 is 1,200.10 + 800.20 + 450.30 =
2,450.60; line 12 is 1,549.40; line 13 is 2,686.10. Higher-income partner (their YT428 line 8 of
7,923.71): line 7 is 7,923.71 / 0.064 = 123,807.97 (to the cent), with line 11 of 20,149.23 line 12
is 103,658.74 and line 13 is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_yt.catalog as yt
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError, InputAboveBoundError, SubCentAmountError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.non_refundable_credits import (
    SPOUSE_NOT_SEPARATED_90_DAYS,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import PARTNER_BIRTH_YEAR

D = Decimal
YUKON = JurisdictionCode("CA-YT")
LOW = {
    "age_amount_line_1_input": "1234.50",
    "infirm_children_amount_line_2": "400.00",
    "pension_income_amount_line_3": "800.25",
    "disability_amount_line_4": "1500.75",
    "tuition_amount_line_5": "300.00",
    "spouse_taxable_income_line_7_input": "4000.00",
    "line_8_input": "1200.10",
    "line_9_input": "800.20",
    "line_10_input": "450.30",
}
HIGH = {
    **LOW,
    "spouse_taxable_income_line_7_input": "130000.00",
    "spouse_tax_line_7_input": "7923.71",
    "line_8_input": "15780.00",
    "line_9_input": "4369.23",
    "line_10_input": "0",
}


def _compute(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> dict[str, tuple[Worksheet, ...]]:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [
        Artifact(getattr(yt, f"YT428_S2_{name.upper()}"), D(v)) for name, v in figures.items()
    ]
    if partner_birth_year is not None:
        artifacts.append(Artifact(PARTNER_BIRTH_YEAR, partner_birth_year))
    if not_separated is not None:
        artifacts.append(Artifact(SPOUSE_NOT_SEPARATED_90_DAYS, not_separated))
    return build_tax_computation().compute(TaxCalculationRequest(YUKON, 2025, tuple(artifacts)))


def _s2(
    figures: dict[str, str],
    partner_birth_year: int | None = 1950,
    not_separated: int | None = None,
) -> Worksheet:
    (sheet,) = _compute(figures, partner_birth_year, not_separated)["ca-yt/yt428_s2"]
    return sheet


@pytest.mark.parametrize(
    ("figures", "expected"),
    [
        (LOW, {"6": "4235.50", "7": "4000.00", "11": "2450.60", "12": "1549.40", "13": "2686.10"}),
        (
            HIGH,
            {"6": "4235.50", "7": "123807.97", "11": "20149.23", "12": "103658.74", "13": "0.00"},
        ),
        # Nothing typed in: every input is read as 0, so nothing transfers.
        ({}, {"6": "0.00", "7": "0.00", "11": "0.00", "12": "0.00", "13": "0.00"}),
    ],
)
def test_every_line_matches_the_printed_form(
    figures: dict[str, str], expected: dict[str, str]
) -> None:
    kinds = {
        "6": yt.YT428_S2_TRANSFERABLE_AMOUNTS_LINE_6,
        "7": yt.YT428_S2_SPOUSE_INCOME_LINE_7,
        "11": yt.YT428_S2_DEDUCTIONS_LINE_11,
        "12": yt.YT428_S2_ADJUSTED_INCOME_LINE_12,
        "13": yt.YT428_S2_AMOUNTS_TRANSFERRED_LINE_13,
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

    assert sheet.get(yt.YT428_S2_AGE_AMOUNT_LINE_1).value == D(line_1)


def test_yt428_line_33_is_line_13_and_line_34_adds_it() -> None:
    worksheets = _compute(LOW)
    (credits,) = worksheets["ca-yt/yt428_credits"]
    (without,) = _compute({})["ca-yt/yt428_credits"]

    assert credits.get(yt.YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33).value == D(
        "2686.10"
    )
    line_34 = credits.get(yt.YT428_CREDITS_SUBTOTAL_LINE_34).value
    assert line_34 - without.get(yt.YT428_CREDITS_SUBTOTAL_LINE_34).value == D("2686.10")


@pytest.mark.parametrize(
    ("not_separated", "line_13"), [(1, "2686.10"), (0, "0.00"), (None, "2686.10")]
)
def test_a_filer_separated_for_90_days_cannot_claim_the_transfer(
    not_separated: int | None, line_13: str
) -> None:
    sheet = _s2(LOW, not_separated=not_separated)

    assert sheet.get(yt.YT428_S2_AMOUNTS_TRANSFERRED_LINE_13).value == D(line_13)


def test_the_form_carries_its_title() -> None:
    assert _s2(LOW).form_title == (
        "Schedule YT(S2): Territorial Amounts Transferred from your Spouse or Common-Law Partner"
    )


def test_a_pension_income_amount_above_the_printed_maximum_is_refused() -> None:
    with pytest.raises(InputAboveBoundError):
        _s2({**LOW, "pension_income_amount_line_3": "2000.01"})


@pytest.mark.parametrize(
    "left_out",
    [
        # Over 57,375 with their line 8 left out: the transfer must not be claimed in full.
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
