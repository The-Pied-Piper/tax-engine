"""The spouse's unused credits that TP-1 line 431 can take (TP-1.G-V, 2025-12, line 431, "Positive
amount on line 430"), as the `ca-qc/tp1_spouse_credits` form of the Quebec take-home manifest works
them out from the spouse's line 275: the tax on it by the brackets of Work Chart 401, less the
credit of the basic personal amount (line 350 at the 14% of line 377.1), read as 0 when the tax is
the more and for a filer without a spouse. The expected figures are hand-computed from the printed
figures (18,571 at 14% is 2,599.94; the first bracket's rate is 14%), not a Revenu Quebec
example."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS
from tests.jurisdictions.ca_qc.tp1_net_income_support import HEADER
from tests.jurisdictions.ca_qc.tp1_tax_support import SPOUSE_CREDITS_PARTS

D = Decimal
FORM = "ca-qc/tp1_spouse_credits"
TRANSFERABLE = "ca-qc/tp1_spouse_unused_credits_transferable"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_275 = "ca-qc/spouse_net_income_line_275"
DECLARATION = f"""\
form:
  name: {FORM}
  required: true
  exports:
    - {TRANSFERABLE}
capabilities: []
"""
PARTS = tuple(part for part in SPOUSE_CREDITS_PARTS if part != "tp1_spouse_credits.yaml")


def _sheet(
    take_home_service: TakeHomeService, *given: tuple[str, Decimal | int | None]
) -> Worksheet:
    starting: list[Artifact[Any]] = [
        Artifact(artifact_kinds().kind(name), value) for name, value in given if value is not None
    ]
    service = take_home_service(HEADER, DECLARATION, *PARTS, *T1_BIRTH_YEAR_PARTS)
    (sheet,) = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(starting))
    )[FORM]
    return sheet


def _transferable(sheet: Worksheet) -> str:
    return str(sheet.get(artifact_kinds().kind(TRANSFERABLE)).value)


@pytest.mark.parametrize(
    ("income", "expected"),
    [
        ("0", "2599.94"),
        ("5000", "1899.94"),
        ("10000.50", "1199.87"),
        ("1000.25", "2459.90"),
        ("18571", "0.00"),
        ("53255", "0.00"),
        ("-500", "2599.94"),
    ],
)
def test_the_spouse_with_a_line_275_has_the_basic_personal_credit_less_their_tax(
    take_home_service: TakeHomeService, income: str, expected: str
) -> None:
    sheet = _sheet(take_home_service, (SPOUSE, 1), (LINE_275, D(income)))

    assert _transferable(sheet) == expected


@pytest.mark.parametrize("income", [None, "0", "5000"])
def test_a_filer_without_a_spouse_has_nothing_transferred(
    take_home_service: TakeHomeService, income: str | None
) -> None:
    given = (LINE_275, None if income is None else D(income))
    sheet = _sheet(take_home_service, (SPOUSE, 0), given)

    assert _transferable(sheet) == "0.00"


def test_a_filer_with_a_spouse_and_no_line_275_is_refused(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(BlankNotAllowedError, match="spouse_net_income_line_275"):
        _sheet(take_home_service, (SPOUSE, 1))


def test_the_parts_read_the_printed_datasets_and_never_a_figure_of_their_own() -> None:
    parts = {
        name: yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
        for name in SPOUSE_CREDITS_PARTS
    }
    steps = {name: part["capabilities"][0] for name, part in parts.items() if part["capabilities"]}

    assert {
        step["params"]["schedule"]
        for step in parts["tp1_spouse_credits_tax.yaml"]["capabilities"]
        if "schedule" in step.get("params", {})
    } == {"ca-qc/brackets_work_chart_401"}
    assert steps["tp1_spouse_credits_line_350.yaml"]["params"] == {
        "amount": "ca-qc/tp1_basic_personal_amount_line_350"
    }
    assert steps["tp1_spouse_credits_line_377_1.yaml"]["params"] == {
        "rate": "ca-qc/tp1_line_377_1_rate"
    }
    assert {step["name"] for step in steps.values()} == {
        "core/first_record_count",
        "core/record_total",
        "core/bracket_column_lower_bound",
        "core/credit_amount",
        "core/apply_rate",
        "core/subtract_not_below_zero",
        "core/times_count",
    }
