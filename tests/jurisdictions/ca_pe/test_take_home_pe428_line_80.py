"""PE428 (2025) line 80, the dependent children reduction, real parts.

Form text (Form PE428, CRA 5002-C): "Line 80: Number of dependent children (do not include a child
on line 63410) Line 60999 multiplied by $300 =".

Box A is the optional count; the printed $300 is the `ca-pe/dependent_children_amount_line_80`
dataset taken through core/credit_amount, and core/times_count gives box B. Hand figures: 2 children
are 600.00, none is 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe.catalog import (
    PE428_REDUCTION_FOR_DEPENDENT_CHILDREN_LINE_80,
)
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import (
    CHAIN_81,
    EXPORTS_80,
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
    service = take_home_service(HEADER, form(*EXPORTS_80), *CHAIN_81)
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


def test_the_part_is_one_times_count_step() -> None:
    assert _part("pe428_line_80.yaml")["capabilities"] == [
        {
            "name": "core/times_count",
            "reference": "80 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": AMOUNT, "count": COUNT},
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(OUTPUT)

    assert kind is PE428_REDUCTION_FOR_DEPENDENT_CHILDREN_LINE_80
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = prince_edward_island_kinds().kind(COUNT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
