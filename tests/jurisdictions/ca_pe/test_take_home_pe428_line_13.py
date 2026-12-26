"""PE428 (2025) line 13, the spouse or common-law partner amount.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 13 and line 58120: Line 11 minus line 12 (if
negative, enter "0") (maximum $12,443) =". Built as ON428 line 13 is: the printed maximum from its
dataset, line 11 less line 12 not below 0, then the lesser of the two. A blank line 12 (no partner
net income) is no claim, so line 13 is blank, and line 19 reads it as 0.

Hand-computed. Net income 0 gives 13,687.00 less 0, held to the maximum 12,443.00; 1,244.00 gives
12,443.00; 5,000.00 gives 8,687.00; 13,687.00 and more gives 0.00; a loss of 500.00 gives
14,187.00, held to 12,443.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import FEDERAL_PARTS, HEADER, form
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
LINE_PART_NAME = "pe428_line_13.yaml"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
BASE = "ca-pe/spouse_amount_base"
LINE_12 = "ca-pe/pe428_spouse_net_income_line_12"
MAXIMUM = "ca-pe/pe428_spouse_or_common_law_partner_amount_maximum"
BEFORE_MAXIMUM = "ca-pe/pe428_spouse_amount_before_maximum_line_13"
LINE = "ca-pe/pe428_spouse_or_common_law_partner_amount_line_13"
PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_5"),
    "pe428_line_11.yaml",
    "pe428_line_12.yaml",
    LINE_PART_NAME,
)


def compute(service: TaxComputationService, salary: str, given: dict[str, str] | None) -> Any:
    """credits_support.compute, giving the spouse answer (a count) as an int."""
    kinds = prince_edward_island_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, int(amount) if kind.value_type is int else D(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets["ca-pe/pe428"]
    return sheet


def line_13(take_home_service: TakeHomeService, partner: str | None) -> Decimal | None:
    service = take_home_service(HEADER, form(LINE), *PARTS)
    given = {} if partner is None else {PARTNER: partner, SPOUSE: "1"}
    sheet = compute(service, "70000", given)
    artifact = sheet.get(prince_edward_island_kinds().kind(LINE))
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("partner", "amount"),
    [
        ("0", "12443.00"),
        ("1244", "12443.00"),
        ("5000", "8687.00"),
        ("13687", "0.00"),
        ("20000", "0.00"),
        ("-500", "12443.00"),
    ],
)
def test_line_13_is_line_11_less_line_12_held_to_the_printed_maximum(
    take_home_service: TakeHomeService, partner: str, amount: str
) -> None:
    assert line_13(take_home_service, partner) == D(amount)


def test_line_13_is_blank_when_no_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_13(take_home_service, None) is None


def test_the_part_is_the_maximum_then_line_11_less_line_12_then_the_lesser_of_the_two() -> None:
    part: Any = yaml.safe_load((PE_PARTS / LINE_PART_NAME).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca-pe/spouse_or_common_law_partner_amount_maximum"},
            "produces": {"output": MAXIMUM},
        },
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"parts": [LINE_12]},
            "blank": {LINE_12: "pass_on"},
            "produces": {"output": LINE_12 + "_not_below_zero"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": BASE, "less": LINE_12 + "_not_below_zero"},
            "blank": {"less": "pass_on"},
            "produces": {"output": BEFORE_MAXIMUM},
        },
        {
            "name": "core/lesser_of",
            "title": "Spouse or common-law partner amount",
            "reference": "13",
            "unit": "ca/cad",
            "consumes": {"amounts": [BEFORE_MAXIMUM, MAXIMUM]},
            "blank": {"amounts": "pass_on"},
            "produces": {"output": LINE},
        },
    ]
