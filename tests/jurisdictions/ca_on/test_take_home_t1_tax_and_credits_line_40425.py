"""T1 line 123 and line 40425, the federal dividend tax credit, from the Federal Worksheet through
the real engine.

Federal Worksheet 5000-D1 (2025), "Line 40425 - Federal dividend tax credit": "Line A: Amount from
line 12000 of your return", "Line 6: Amount from line 12010 of your return Line B Multiplied by
9.0301% =", "Line 2: Amount A minus amount B Line C = multiplied by 15.0198% =" (line 7), "Line 8:
Line 6 plus line 7" and "Line 9: Line 5 plus line 8 Enter this amount on line 40425 of your return."
Lines 1 to 5, the credits shown on the information slips, and Note 1 are not built: lines A and B
take the whole of T1 lines 12000 and 12010, so the credit is those dividends at the two printed
rates, and line 9 is line 8. The
real Ontario manifest is run with the two T1 dividend inputs; T1 line 125 adds the credit to the
credits against basic federal tax, so the total payable falls by it.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
FORM = "ca/t1_tax_and_credits"
PART = (
    Path(tax_engine.jurisdictions.ca.__file__).parent
    / "forms/t1_tax_and_credits/t1_tax_and_credits_line_40425.yaml"
)
PREFIX = "ca/federal_dividend_tax_credit_worksheet_line_"
LINE_40425 = "ca/federal_dividend_tax_credit_line_40425"
DIVIDENDS = "ca/taxable_dividends"
OTHER_THAN_ELIGIBLE = "ca/taxable_dividends_other_than_eligible"


def _figure(name: str, dividends: str | None, other: str | None, salary: str = "30000") -> Decimal:
    kinds = artifact_kinds()
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dividends is not None:
        given.append(Artifact(kinds.kind(DIVIDENDS), D(dividends)))
    if other is not None:
        given.append(Artifact(kinds.kind(OTHER_THAN_ELIGIBLE), D(other)))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    kind = kinds.kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def test_the_part_is_the_printed_worksheet_in_seven_steps() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": FORM}
    assert "inputs" not in part
    steps: list[dict[str, Any]] = part["capabilities"]
    assert [(s["name"], s["reference"], s["produces"]["output"]) for s in steps] == [
        ("core/record_total", "40425 worksheet line A", PREFIX + "a"),
        ("core/record_total", "40425 worksheet line B", PREFIX + "b"),
        ("core/apply_rate", "40425 worksheet line 6", PREFIX + "6"),
        ("core/subtract", "40425 worksheet line C", PREFIX + "c"),
        ("core/apply_rate", "40425 worksheet line 7", PREFIX + "7"),
        ("core/sum", "40425 worksheet line 8", PREFIX + "8"),
        ("core/sum", "40425", LINE_40425),
    ]
    assert steps[2]["params"] == {"rate": "ca/federal_dividend_tax_credit_rate_line_6"}
    assert steps[4]["params"] == {"rate": "ca/federal_dividend_tax_credit_rate_line_7"}


def test_lines_12000_of_1000_and_12010_of_400_give_the_worksheet_figures() -> None:
    # Line 6 is 400 at 9.0301%, line C is 600 and line 7 is 600 at 15.0198%.
    assert _figure(PREFIX + "6", "1000", "400") == D("36.12")
    assert _figure(PREFIX + "7", "1000", "400") == D("90.12")
    assert _figure(PREFIX + "8", "1000", "400") == D("126.24")
    assert _figure(LINE_40425, "1000", "400") == D("126.24")


def test_a_caller_who_gives_line_12000_alone_has_all_of_it_at_the_second_rate() -> None:
    assert _figure(PREFIX + "6", "1000", None) == D("0.00")
    assert _figure(LINE_40425, "1000", None) == D("150.20")


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        # With line 12000 equal to line 12010, line C is 0, so line 6 alone: 9.0301% of 25 is
        # 2.257525 and of 5.5 is 0.4966555, each rounded to the cent.
        ("25", "2.26"),
        ("5.5", "0.50"),
    ],
)
def test_line_6_is_rounded_half_up_to_the_cent(amount: str, expected: str) -> None:
    assert _figure(LINE_40425, amount, amount) == D(expected)


def test_a_caller_who_gives_neither_line_has_no_federal_dividend_tax_credit() -> None:
    assert _figure(LINE_40425, None, None) == D("0.00")


def test_the_credit_reduces_the_basic_federal_tax_through_line_125() -> None:
    # $30,000 salary and 13,800 of line 12000 (10,000 of eligible dividends, grossed up 38%): the
    # credit is 15.0198% of 13,800 = 2,072.73, and line 125 is line 35000 plus that credit.
    credit = _figure(LINE_40425, "13800", None)
    plain = _figure("ca/credits_against_basic_federal_tax", None, None)
    with_dividends = _figure("ca/credits_against_basic_federal_tax", "13800", None)

    assert credit == D("2072.73")
    assert with_dividends - plain == credit
