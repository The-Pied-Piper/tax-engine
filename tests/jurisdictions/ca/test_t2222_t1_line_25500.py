"""T1 line 66 and line 25500 "Northern residents deductions" is the Form T2222 line 19 figure.

Form T2222 (2025) line 19: "Line 17 plus line 18 Enter this amount on line 25500 of your return.
Northern residents deductions". T1 line 25500 is a computed step of
`ca/t1_deductions_from_net_income` (`t1_deductions_from_net_income_line_25500.yaml`), a
`core/record_total` over the form's export
`ca/t2222.t2222_line_19` read optionally (blank `pass_on`), as line 47900 reads the provincial
credits. A return that imports no T2222 has line 25500 blank, read as 0 by line 25700, so its
figures are unchanged. It is no longer an optional input of the form.

The table is the ticket's: 365 days and 365 additional days, no travel, no special work site.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.trace import BlankPassedOnLine
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import FEDERAL_FORMS
from tests.t2222_support import days, figure, kind, t1, t1_income, worksheets

D = Decimal
PART = (
    FEDERAL_FORMS
    / "t1_deductions_from_net_income"
    / "t1_deductions_from_net_income_line_25500.yaml"
)
INPUTS = (
    FEDERAL_FORMS
    / "t1_deductions_from_net_income"
    / "t1_deductions_from_net_income_line_25700_inputs.yaml"
)

# salary: (net income 23600, line 19 = line 25500, taxable income 26000).
TABLE = [
    ("20000", "19835.00", "3967.00", "15868.00"),
    ("30000", "29735.00", "5947.00", "23788.00"),
    ("70000", "69335.00", "8030.00", "61305.00"),
    ("200000", "198926.00", "8030.00", "190896.00"),
]


@pytest.mark.parametrize(("salary", "net_income", "line_19", "taxable_income"), TABLE)
def test_t1_line_25500_shows_t2222_line_19_and_line_26000_takes_it_off_net_income(
    tmp_path: Path, salary: str, net_income: str, line_19: str, taxable_income: str
) -> None:
    sheets = worksheets(tmp_path, salary, *days(365, 365))
    sheet = t1(sheets)

    assert figure(sheets["ca/t2222"][0], "ca/t2222_line_19") == D(line_19)
    assert figure(t1_income(sheets), "ca/net_income") == D(net_income)
    assert figure(sheet, "ca/t1_line_25500") == D(line_19)
    assert figure(sheet, "ca/deductions_from_net_income") == D(line_19)
    assert figure(sheet, "ca/taxable_income") == D(taxable_income)


@pytest.mark.parametrize("salary", ["20000", "70000"])
def test_a_t2222_with_no_days_deducts_nothing(tmp_path: Path, salary: str) -> None:
    # Both lines of days are blank, read as 0: line 19 is 0.00 and line 26000 is net income.
    sheets = worksheets(tmp_path, salary)
    sheet = t1(sheets)

    assert figure(sheet, "ca/t1_line_25500") == D("0.00")
    assert figure(sheet, "ca/taxable_income") == figure(t1_income(sheets), "ca/net_income")


@pytest.mark.parametrize(("salary", "net_income"), [("20000", "19835.00"), ("70000", "69335.00")])
def test_without_a_t2222_line_25500_is_blank_and_line_26000_is_net_income(
    tmp_path: Path, salary: str, net_income: str
) -> None:
    sheet = t1(worksheets(tmp_path, salary, with_t2222=False))

    assert sheet.get(kind("ca/t1_line_25500")).is_blank
    assert figure(sheet, "ca/taxable_income") == D(net_income)


@pytest.mark.parametrize(("salary", "net_income"), [("20000", "19835.00"), ("70000", "69335.00")])
def test_the_ontario_return_has_no_t2222_so_line_25500_is_blank_and_nothing_changes(
    salary: str, net_income: str
) -> None:
    # The real bundled Ontario manifest, the salary the only input, as before this form existed.
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (sheet,) = sheets["ca/t1_deductions_from_net_income"]

    assert sheet.get(kind("ca/t1_line_25500")).is_blank
    assert figure(sheet, "ca/taxable_income") == D(net_income)
    assert "ca/t2222" not in sheets


def test_line_25500_is_blank_because_the_t2222_figure_is_passed_on(tmp_path: Path) -> None:
    sheet = t1(worksheets(tmp_path, "70000", with_t2222=False))
    output = kind("ca/t1_line_25500")

    (traced,) = [
        each
        for each in sheet.trace
        if isinstance(each, BlankPassedOnLine) and each.output is output
    ]
    assert [each.identifier for each in traced.because] == ["ca/t2222.t2222_line_19"]


def test_the_part_totals_the_optional_t2222_export_and_passes_a_blank_on() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))
    (step,) = part["capabilities"]

    assert part["form"] == {"name": "ca/t1_deductions_from_net_income"}
    assert {key: value for key, value in step.items() if key != "title"} == {
        "name": "core/record_total",
        "reference": "25500",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t2222.t2222_line_19"},
        "optional": {"records": "ca/t2222_line_19"},
        "blank": {"records": "pass_on"},
        "produces": {"output": "ca/t1_line_25500"},
    }


def test_line_25500_is_no_longer_an_input_of_the_form() -> None:
    part: dict[str, Any] = yaml.safe_load(INPUTS.read_text(encoding="utf-8"))
    names = [each["name"] for each in part["inputs"]]

    assert "ca/t1_line_25500" not in names
    assert len(names) == 9
