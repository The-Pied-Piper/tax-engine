"""The Nunavut return exports the two rates and the NU428 form exports the lines the return reads.

Through the registered engine (`build_tax_computation().compute`, as the line tests read the
return): the return summary holds the average and the marginal income tax rate, the NU428 form
holds the line 5 rate and line 66 "Line 64 minus line 65 (if negative, enter "0")", and the NU428
credits form holds the age amount lines it exports (worksheet line 4 and line 10 before its printed
maximum check, which the marginal rate reads). The 2025
manifest serves 2026, so the return summary and line 5 checks run for both years; line 66 is
pinned for 2025, at the figures with the Northern residents deduction in (a blank T2222 days is
read as 365). The export lists themselves are pinned in `test_manifest_header.py` and
`test_form_nu428.py`.
"""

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
from tax_engine.registrations import artifact_kinds

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")


def _sheet(year: int, salary: str, form: str) -> Worksheet:
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, year, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )
    (sheet,) = worksheets[form]
    return sheet


def _value(sheet: Worksheet, name: str) -> Decimal:
    kind = artifact_kinds().kind(name)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    "name",
    [
        "ca/refund_or_balance_owing",
        "ca-nu/average_tax_rate",
        "ca-nu/marginal_tax_rate",
    ],
)
def test_the_return_summary_holds_each_of_its_three_outputs(year: int, name: str) -> None:
    sheet = _sheet(year, "70000", "ca-nu/return")

    assert isinstance(_value(sheet, name), Decimal)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("salary", "line_5"),
    [("20000", "0.04"), ("70000", "0.07")],
)
def test_the_nu428_form_exports_the_line_5_rate(year: int, salary: str, line_5: str) -> None:
    # Line 5 prints the rate of the column line 1 falls in: 4% up to 54,707, 7% up to 109,413, 9%
    # up to 177,881 and 11.5% above it (the other columns are checked in the line 5 test).
    sheet = _sheet(year, salary, "ca-nu/nu428")

    assert _value(sheet, "ca-nu/nu428_bracket_rate_line_5") == D(line_5)


@pytest.mark.parametrize(
    ("salary", "line_66"),
    [("20000", "0.00"), ("70000", "1704.41")],
)
def test_the_nu428_form_exports_line_66(salary: str, line_66: str) -> None:
    # Nothing is subtracted after line 66 for a salary-only filer, so line 66 is the Nunavut tax
    # after credits, less the Northern residents deduction's fall in the tax.
    sheet = _sheet(2025, salary, "ca-nu/nu428")

    assert _value(sheet, "ca-nu/nu428_nunavut_tax_line_66") == D(line_66)


@pytest.mark.parametrize(
    ("year", "salary", "line_4", "claimed"),
    [
        (2025, "20000", "0.00", "0.00"),
        (2025, "50000", "4013.00", "0.00"),
        (2025, "100000", "53404.00", "0.00"),
        (2026, "50000", "3103.00", "0.00"),
    ],
)
def test_the_nu428_credits_form_exports_the_age_lines_as_nothing_claimed_without_a_birth_year(
    year: int, salary: str, line_4: str, claimed: str
) -> None:
    # Worksheet line 4 is the net income over the threshold (45,522.00 in 2025, 46,432.00 in 2026;
    # the net income is the salary less the enhanced and second additional CPP), and with no year of
    # birth the age amount claimed is 0.
    sheet = _sheet(year, salary, "ca-nu/nu428_credits")

    assert _value(sheet, "ca-nu/worksheet_nu428_age_amount_line_4") == D(line_4)
    assert _value(sheet, "ca-nu/nu428_age_amount_claimed_line_10") == D(claimed)
