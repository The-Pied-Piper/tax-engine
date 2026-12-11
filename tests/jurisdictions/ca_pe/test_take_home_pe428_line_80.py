"""PE428 (2025) line 80, the dependent children reduction, real parts.

Form text (Form PE428, CRA 5002-C): "Line 80: Number of dependent children (do not include a child
on line 63410) Line 60999 multiplied by $300 =".

Box A is the optional count; the printed $300 is the `ca-pe/dependent_children_amount_line_80`
dataset taken through core/credit_amount, and core/multiply gives box B. Hand figures: 2 children
are 600.00, none is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe.catalog import (
    DEPENDENT_CHILDREN_AMOUNT_LINE_80,
    PE428_REDUCTION_FOR_DEPENDENT_CHILDREN_LINE_80,
)
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import (
    CHAIN_81,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
COUNT = "ca-pe/pe428_dependent_children_number_line_80"
AMOUNT = "ca-pe/dependent_children_amount_line_80"
OUTPUT = "ca-pe/pe428_reduction_for_dependent_children_line_80"
TOTAL = "ca-pe/pe428_low_income_reductions_total_line_81"
EXPORTS = (
    "ca-pe/pe428_tax_line_67",
    "ca-pe/pe428_net_income_line_68",
    "ca-pe/pe428_uccb_repayment_line_69",
    "ca-pe/pe428_family_income_line_70",
    "ca-pe/pe428_uccb_income_line_71",
    "ca-pe/pe428_adjusted_family_income_line_72",
    "ca-pe/low_income_reduction_basic",
    AMOUNT,
    OUTPUT,
    TOTAL,
)


@pytest.mark.parametrize(
    ("given", "line_80", "line_81"),
    [
        ({}, "0.00", "350.00"),
        ({COUNT: "1"}, "300.00", "650.00"),
        ({COUNT: "2"}, "600.00", "950.00"),
    ],
)
def test_line_80_is_the_count_times_300_and_line_81_adds_it(
    take_home_service: TakeHomeService, given: dict[str, str], line_80: str, line_81: str
) -> None:
    service = take_home_service(HEADER, form(*EXPORTS), *CHAIN_81)
    sheet = compute(service, "20000", given)

    assert value(sheet, AMOUNT) == D("300.00")
    assert value(sheet, OUTPUT) == D(line_80)
    assert value(sheet, TOTAL) == D(line_81)


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((PE_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    return part


def test_the_parts_are_the_amount_step_and_the_product_step() -> None:
    assert _part("pe428_line_80_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": AMOUNT},
            "produces": {"output": AMOUNT},
        }
    ]
    assert _part("pe428_line_80.yaml")["capabilities"] == [
        {
            "name": "core/multiply",
            "reference": "80 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"multiplicand": COUNT, "multiplier": AMOUNT},
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kinds_are_registered_non_negative_amount_kinds() -> None:
    kinds = prince_edward_island_kinds()

    assert kinds.kind(AMOUNT) is DEPENDENT_CHILDREN_AMOUNT_LINE_80
    assert kinds.kind(OUTPUT) is PE428_REDUCTION_FOR_DEPENDENT_CHILDREN_LINE_80
    for identifier in (AMOUNT, OUTPUT):
        assert isinstance(kinds.kind(identifier), AmountKind)
        assert non_negative(kinds.kind(identifier))
