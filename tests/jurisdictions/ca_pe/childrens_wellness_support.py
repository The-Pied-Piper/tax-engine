"""Shared helpers of the children's wellness tax credit tests: part loader, identifiers, sheets."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.record_list import RecordList
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
COLUMN_FORM = "ca-pe/childrens_wellness_tax_credit"
FEES_PAID = "ca-pe/childrens_wellness_tax_credit_fees_paid"
CLAIM = "ca-pe/childrens_wellness_tax_credit_claim"
MAXIMUM = "ca-pe/childrens_wellness_tax_credit_maximum"
LINE_28 = "ca-pe/pe428_childrens_wellness_tax_credit_line_28"
PE428 = "ca-pe/pe428"
PRINTED_BASIS = "Line 28 and line 58365: Children's wellness tax credit"


def part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((PE_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def children(*fees: str) -> Artifact[Any]:
    kinds = prince_edward_island_kinds()
    list_kind: Any = kinds.kind(COLUMN_FORM)
    records = [{kinds.kind(FEES_PAID): D(paid)} for paid in fees]
    return Artifact(list_kind, RecordList(list_kind.fields, records))


def sheets(*fees: str) -> dict[str, tuple[Worksheet, ...]]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if fees:
        given.append(children(*fees))
    return build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(given))
    )


def amount(sheet: Worksheet, identifier: str) -> Decimal:
    kind = prince_edward_island_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value
