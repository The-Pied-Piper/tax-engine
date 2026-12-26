"""PE428 (2025) line 12, the spouse's or common-law partner's net income.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 12: Your spouse's or common-law partner's net
income from line 23600 of their return". It is the figure Schedule 5 line 4 asks for, so line 12
reads Schedule 5's export (`ca/schedule_5.spouse_net_income_line_4_if_spouse`) and never asks
again. It is signed, and a request that gives no figure leaves it blank.

The manifest part is loaded from the package, beside the real Schedule 5 and the T1 forms it reads.
The header and the form's export are made up here, because the shared scaffold owns them.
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
from tax_engine.domain.errors import BlankNotAllowedError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import FEDERAL_PARTS, HEADER, form
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
PART_NAME = "pe428_line_12.yaml"
IDENTIFIER = "ca-pe/pe428_spouse_net_income_line_12"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
PARTS = (*FEDERAL_PARTS, *form_part_names("schedule_5"), PART_NAME)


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


def line_12(
    take_home_service: TakeHomeService, partner: str | None, spouse: str | None = "1"
) -> Decimal | None:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    given = {} if partner is None else {PARTNER: partner}
    if spouse is not None:
        given[SPOUSE] = spouse
    sheet = compute(service, "70000", given)
    artifact = sheet.get(prince_edward_island_kinds().kind(IDENTIFIER))
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize("partner", ["0", "20000.50", "-500"])
def test_line_12_is_the_partner_net_income_schedule_5_holds(
    take_home_service: TakeHomeService, partner: str
) -> None:
    assert line_12(take_home_service, partner) == D(partner)


def test_line_12_is_blank_when_no_partner_net_income_is_given_without_a_spouse(
    take_home_service: TakeHomeService,
) -> None:
    assert line_12(take_home_service, None, "0") is None


def test_a_spouse_without_a_partner_net_income_is_refused(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(BlankNotAllowedError, match="'spouse_net_income_line_4' was left blank"):
        line_12(take_home_service, None)


@pytest.mark.parametrize("spouse", [None, "0"])
def test_line_12_is_blank_when_the_partner_net_income_is_given_without_a_spouse(
    take_home_service: TakeHomeService, spouse: str | None
) -> None:
    assert line_12(take_home_service, "20000", spouse) is None


def test_the_part_is_one_titled_unnumbered_record_total_that_passes_the_blank_on() -> None:
    part: Any = yaml.safe_load((PE_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Spouse or common-law partner's net income",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_5.spouse_net_income_line_4_if_spouse"},
            "blank": {"records": {"ca/spouse_net_income_line_4_if_spouse": "pass_on"}},
            "produces": {"output": IDENTIFIER},
        }
    ]
