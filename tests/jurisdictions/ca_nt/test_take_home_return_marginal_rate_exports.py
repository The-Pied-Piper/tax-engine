"""The Northwest Territories forms export the lines the return summary's marginal rate reads.

Through the registered engine: the NT428 form holds the line 5 rate and the line 66 figure it
exports, the credits form holds the age amount lines it exports, and the return summary holds the
marginal rate. The export lists themselves are pinned in `test_form_nt428.py`."""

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
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds

D = Decimal


def _sheet(salary: str, form: str) -> Worksheet:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-NT"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (sheet,) = worksheets[form]
    return sheet


def _value(sheet: Worksheet, name: str) -> Decimal:
    kind = northwest_territories_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def test_the_return_summary_holds_each_of_its_three_outputs() -> None:
    sheet = _sheet("70000", "ca-nt/return")

    for name in (
        "ca/refund_or_balance_owing",
        "ca-nt/average_tax_rate",
        "ca-nt/marginal_tax_rate",
    ):
        assert isinstance(_value(sheet, name), Decimal)


@pytest.mark.parametrize(
    ("salary", "line_5"),
    [("20000", "0.059"), ("65000", "0.086"), ("120000", "0.122"), ("200000", "0.1405")],
)
def test_the_nt428_form_exports_the_line_5_rate_of_the_column_taxable_income_falls_in(
    salary: str, line_5: str
) -> None:
    sheet = _sheet(salary, "ca-nt/nt428")

    assert _value(sheet, "ca-nt/nt428_bracket_rate_line_5") == D(line_5)


@pytest.mark.parametrize(
    ("salary", "line_66"),
    [("20000", "0.00"), ("30000", "244.39"), ("70000", "2558.75")],
)
def test_the_nt428_form_exports_line_66(salary: str, line_66: str) -> None:
    sheet = _sheet(salary, "ca-nt/nt428")

    assert _value(sheet, "ca-nt/nt428_northwest_territories_tax_line_66") == D(line_66)


@pytest.mark.parametrize(
    ("salary", "line_4", "claimed"),
    [("20000", "0.00", "0"), ("50000", "4013.00", "0"), ("100000", "53404.00", "0")],
)
def test_the_nt428_form_exports_the_age_amount_lines_as_nothing_claimed_without_a_birth_year(
    salary: str, line_4: str, claimed: str
) -> None:
    sheet = _sheet(salary, "ca-nt/nt428_credits")

    assert _value(sheet, "ca-nt/worksheet_nt428_age_amount_line_4") == D(line_4)
    assert _value(sheet, "ca-nt/nt428_age_amount_claimed_line_10") == D(claimed)
