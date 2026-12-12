"""PE428 (2025) line 80, the printed $300 of the dependent children row, as the Prince Edward
Island take-home manifest wires it.

Form text (Form PE428, CRA 5002-C): "multiplied by $300 =". `core/credit_amount` takes the printed
300 from the `ca-pe/dependent_children_amount_line_80` dataset; it is not a line of the form, so it
has no reference.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe.catalog import DEPENDENT_CHILDREN_AMOUNT_LINE_80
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

PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
AMOUNT = "ca-pe/dependent_children_amount_line_80"


def test_line_80_amount_is_the_printed_figure(take_home_service: TakeHomeService) -> None:
    service = take_home_service(HEADER, form(*EXPORTS_80), *CHAIN_81)

    assert value(compute(service, "20000"), AMOUNT) == Decimal("300.00")


def test_the_part_is_one_credit_amount_step() -> None:
    part: Any = yaml.safe_load((PE_PARTS / "pe428_line_80_amount.yaml").read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": AMOUNT},
            "produces": {"output": AMOUNT},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(AMOUNT)

    assert kind is DEPENDENT_CHILDREN_AMOUNT_LINE_80
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
