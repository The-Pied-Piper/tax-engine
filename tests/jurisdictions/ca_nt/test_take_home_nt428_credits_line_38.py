"""NT428 (2025) line 38, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 38: Amount from line 23600 of your return". The
line is a copy, so its one step is a core/record_total over the export that gives it
(ca/t1_taxable_income.net_income), as Newfoundland and Labrador's line it mirrors is.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_nt.catalog import NT428_NET_INCOME_LINE_38
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_net_income_line_38"
PART_NAME = "nt428_credits_line_38.yaml"

PARTS = (
    *FEDERAL_PARTS,
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "19835.00"), ("30000", "29735.00"), ("70000", "69335.00"), ("200000", "198926.00")],
)
def test_line_38_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_record_total_step_over_the_export() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Amount from line 23600 of your return",
        "reference": "38",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_taxable_income.net_income"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_NET_INCOME_LINE_38
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
