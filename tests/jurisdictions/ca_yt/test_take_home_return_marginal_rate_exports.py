"""The Yukon forms export the lines the return summary's marginal rate reads.

Through the registered engine: the YT428 form holds the line 5 rate and the line 79 figure it
exports, the T1 personal amounts form holds the age amount lines the return reads, and the return
summary holds the marginal rate. The export lists themselves are pinned in `test_form_yt428.py`."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_yt.support import yukon_kinds

D = Decimal


def _sheet(salary: str, form: str) -> Worksheet:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-YT"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (sheet,) = worksheets[form]
    return sheet


def _value(sheet: Worksheet, name: str) -> Decimal:
    kind = yukon_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def test_the_return_summary_holds_each_of_its_three_outputs() -> None:
    sheet = _sheet("70000", "ca-yt/return")

    for name in (
        "ca/refund_or_balance_owing",
        "ca-yt/average_tax_rate",
        "ca-yt/marginal_tax_rate",
    ):
        assert isinstance(_value(sheet, name), Decimal)


@pytest.mark.parametrize(
    ("salary", "line_5"),
    [
        ("20000", "0.064"),
        ("70000", "0.09"),
        ("130000", "0.109"),
        ("200000", "0.128"),
    ],
)
def test_the_yt428_form_exports_the_line_5_rate_of_the_column_taxable_income_falls_in(
    salary: str, line_5: str
) -> None:
    sheet = _sheet(salary, "ca-yt/yt428")

    assert _value(sheet, "ca-yt/yt428_bracket_rate_line_5") == D(line_5)


@pytest.mark.parametrize(
    ("salary", "line_79"),
    [("20000", "0.00"), ("30000", "280.59"), ("70000", "2619.67")],
)
def test_the_yt428_form_exports_line_79(salary: str, line_79: str) -> None:
    sheet = _sheet(salary, "ca-yt/yt428")

    assert _value(sheet, "ca-yt/yt428_yukon_tax_line_79") == D(line_79)


@pytest.mark.parametrize(
    ("salary", "line_4", "claimed"),
    [("20000", "0.00", "0"), ("50000", "4013.00", "0"), ("100000", "53404.00", "0")],
)
def test_the_t1_personal_amounts_form_exports_the_age_lines_as_nothing_claimed_without_a_birth_year(
    salary: str, line_4: str, claimed: str
) -> None:
    sheet = _sheet(salary, "ca/t1_personal_amounts_copied_by_provinces")

    assert _value(sheet, "ca/age_income_over_threshold") == D(line_4)
    assert _value(sheet, "ca/age_amount_claimed") == D(claimed)
