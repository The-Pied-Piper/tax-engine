"""What the PE428 line 18 tests (the amount for young children, 2025) share: the real parts of the
chart and of lines 58229 and 18 composed over a test-local form declaration, the identifiers, and
the real part files read back as data."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    children,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
CHART = "ca-pe/young_children_chart"
CHART_MONTHS = "ca-pe/young_children_eligible_months"
LINE_58229 = "ca-pe/pe428_young_children_months_line_58229"
LINE_18_AMOUNT = "ca-pe/young_children_amount_per_month_line_18"
LINE_18 = "ca-pe/pe428_young_children_amount_line_18"
Born = tuple[tuple[int, int, int], ...]


def service(take_home_service: TakeHomeService, *exports: str) -> TaxComputationService:
    """The engine over the federal salary parts and the real parts of the chart, line 58229 and
    line 18, under a test-local header and a form declaration exporting `exports`."""
    return take_home_service(
        HEADER, form(*dict.fromkeys((*exports, LINE_18))), *FEDERAL_PARTS, *CHART_PARTS
    )


def line(
    take_home_service: TakeHomeService, salary: str, identifier: str, born: Born = ()
) -> Decimal:
    """The figure of the kind `identifier` on the form's sheet for `salary` and the children."""
    sheet: Worksheet = compute(service(take_home_service, identifier), salary, born=born)
    return value(sheet, identifier)


def chart_months(take_home_service: TakeHomeService, salary: str, born: Born) -> list[Decimal]:
    """The eligible months of each child's column of the chart, in the caller's order."""
    request = TaxCalculationRequest(
        JurisdictionCode("CA-PE"),
        2025,
        (Artifact(EMPLOYMENT_INCOME, Decimal(salary)), children(*born)),
    )
    worksheets = service(take_home_service, LINE_58229).compute(request)
    kind = prince_edward_island_kinds().kind(CHART_MONTHS)
    return [sheet.get(kind).value for sheet in worksheets[CHART]]


def part(name: str) -> dict[str, Any]:
    """The real part file `name`, as data."""
    loaded = yaml.safe_load((PE_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded
