"""YT428 (2025) line 10 over the optional year of birth, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 10 and line 58080: Age amount (amount from line
30100 of your return) (maximum $9,028)". The line is a copy of T1 line 30100, which the T1
personal amounts copied by provinces form builds from the year of birth and the net income
(Federal Worksheet 5000-D1 "Line 30100 - Age amount": maximum 9,028.00, threshold 45,522.00, rate
15%). A request that leaves the year out is not born in 1960 or earlier: line 10 is 0.00.
Figures hand-computed from the printed forms: a filer born in 1950 is past 70 and pays no CPP
(Schedule 8), so the net income (T1 line 23600) is the salary. At $20,000 and $30,000 it is at or
below the 45,522.00 threshold, so the amount is the maximum 9,028.00; at $70,000 it is 9,028.00 -
15% of (70,000.00 - 45,522.00) = 9,028.00 - 3,671.70 = 5,356.30.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_yt.catalog import YT428_AGE_AMOUNT_LINE_10
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import (
    FEDERAL_PARTS,
    FORM_NAME,
    HEADER,
    form,
    value,
)
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_age_amount_line_10"
PART_NAME = "yt428_credits_line_10.yaml"
PARTS = (
    *FEDERAL_PARTS,
    "yt428_credits_line_10.yaml",
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, born: int | None, year: int = 2025
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if born is not None:
        given.append(Artifact(BIRTH_YEAR, born))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-YT"), year, tuple(given))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "9028.00"), ("30000", "9028.00"), ("70000", "5356.30")],
)
def test_line_10_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary, 1950), IDENTIFIER) == D(expected)


@pytest.mark.parametrize("salary", ["20000", "30000", "70000"])
def test_line_10_is_zero_for_the_default_filer_with_no_birth_year(
    take_home_service: TakeHomeService, salary: str
) -> None:
    assert value(_sheet(take_home_service, salary, None), IDENTIFIER) == D("0.00")


@pytest.mark.parametrize(("born", "expected"), [(1960, "9028.00"), (1961, "0.00")])
def test_the_cutoff_is_born_in_1960_or_earlier(
    take_home_service: TakeHomeService, born: int, expected: str
) -> None:
    assert value(_sheet(take_home_service, "20000", born), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_step_exactly_as_the_form_prints_it() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Age amount (amount from line 30100 of your return) (maximum $9,028)",
        "reference": "10",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_personal_amounts_copied_by_provinces.age_amount"},
        "produces": {"output": "ca-yt/yt428_age_amount_line_10"},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_AGE_AMOUNT_LINE_10
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
