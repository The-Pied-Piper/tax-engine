"""PE428 (2025) line 28, the children's wellness tax credit, from the real parts.

Form text (CRA 5002-PC, page 5, confirmed): "Line 58365 - Children's wellness tax credit. You can
claim up to $1,000 per child for fees paid in 2025 ..."; Form PE428 prints "Line 28 and line 58365:
Children's wellness tax credit" with no worksheet. The credit is priced per child, so it is a column
form (one instance for each child the caller lists, `min_instances: 0`) with a `core/capped_amount`
step against the `ca-pe/childrens_wellness_tax_credit_maximum` dataset, and line 28 is the
`core/record_total` of the per-child claims. A caller lists no child by default, so line 28 is 0.00.

Mirrors the Manitoba other-dependants column form. The figures are worked by hand (not a CRA
example): fees of 1,500.00 and 400.00 claim 1,000.00 and 400.00, and line 28 is 1,400.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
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
from tax_engine.jurisdictions.ca_pe.catalog import PE428_CHILDRENS_WELLNESS_TAX_CREDIT_LINE_28
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
COLUMN_FORM = "ca-pe/childrens_wellness_tax_credit"
FEES_PAID = "ca-pe/childrens_wellness_tax_credit_fees_paid"
CLAIM = "ca-pe/childrens_wellness_tax_credit_claim"
MAXIMUM = "ca-pe/childrens_wellness_tax_credit_maximum"
LINE_28 = "ca-pe/pe428_childrens_wellness_tax_credit_line_28"
PE428 = "ca-pe/pe428"
PRINTED_BASIS = "Line 28 and line 58365: Children's wellness tax credit"


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((PE_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _children(*fees: str) -> Artifact[Any]:
    kinds = prince_edward_island_kinds()
    list_kind: Any = kinds.kind(COLUMN_FORM)
    records = [{kinds.kind(FEES_PAID): D(paid)} for paid in fees]
    return Artifact(list_kind, RecordList(list_kind.fields, records))


def _sheets(*fees: str) -> dict[str, tuple[Worksheet, ...]]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if fees:
        given.append(_children(*fees))
    return build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(given))
    )


def _amount(sheet: Worksheet, identifier: str) -> Decimal:
    kind = prince_edward_island_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return sheet.get(kind).value


def test_the_column_form_runs_once_for_each_child_and_exports_the_claim() -> None:
    form = _part("childrens_wellness_tax_credit.yaml")["form"]

    assert form["name"] == COLUMN_FORM
    assert form["required"] is True
    assert form["instances"] == COLUMN_FORM
    assert form["min_instances"] == 0
    assert form["exports"] == [CLAIM]
    (field,) = form["fields"]
    assert field["name"] == FEES_PAID
    assert field["unit"] == "ca/cad"
    assert field["required"] is True


def test_the_input_part_is_an_optional_list_of_children_defaulting_to_none() -> None:
    part = _part("childrens_wellness_tax_credit_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": COLUMN_FORM}
    (declared,) = part["inputs"]
    assert declared["name"] == COLUMN_FORM
    assert declared["required"] is False
    assert declared["default"] == []
    assert declared["basis"] == PRINTED_BASIS


def test_the_claim_is_the_fees_capped_at_the_dataset_maximum() -> None:
    assert _part("childrens_wellness_tax_credit_claim.yaml") == {
        "form": {"name": COLUMN_FORM},
        "capabilities": [
            {
                "name": "core/capped_amount",
                "unit": "ca/cad",
                "params": {"cap": MAXIMUM},
                "consumes": {"base": FEES_PAID},
                "produces": {"output": CLAIM},
            }
        ],
    }


def test_line_28_is_the_record_total_of_the_claims() -> None:
    assert _part("pe428_line_28.yaml") == {
        "form": {"name": PE428},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Children's wellness tax credit",
                "reference": "28",
                "unit": "ca/cad",
                "consumes": {
                    "records": f"{COLUMN_FORM}.{CLAIM.removeprefix('ca-pe/')}",
                },
                "produces": {"output": LINE_28},
            }
        ],
    }


def test_the_line_28_kind_is_unchanged_and_the_input_part_is_gone() -> None:
    kind = prince_edward_island_kinds().kind(LINE_28)

    assert kind is PE428_CHILDRENS_WELLNESS_TAX_CREDIT_LINE_28
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert not (PE_PARTS / "pe428_line_28_input.yaml").exists()


def test_each_child_claims_the_lesser_of_the_fees_and_the_maximum() -> None:
    columns = _sheets("1500.00", "400.00", "1000.00")[COLUMN_FORM]

    assert [_amount(sheet, CLAIM) for sheet in columns] == [D("1000.00"), D("400.00"), D("1000.00")]


@pytest.mark.parametrize(
    ("fees", "line_28"),
    [((), "0"), (("400.00",), "400.00"), (("1500.00", "400.00"), "1400.00")],
)
def test_line_28_adds_the_claims(fees: tuple[str, ...], line_28: str) -> None:
    (sheet,) = _sheets(*fees)[PE428]

    assert _amount(sheet, LINE_28) == D(line_28)
