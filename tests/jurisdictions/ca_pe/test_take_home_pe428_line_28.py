"""PE428 line 28, Children's wellness tax credit: the total of the per-child claims, from the real
parts."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe.catalog import PE428_CHILDRENS_WELLNESS_TAX_CREDIT_LINE_28
from tests.jurisdictions.ca_pe.childrens_wellness_support import (
    CLAIM,
    COLUMN_FORM,
    LINE_28,
    PE428,
    PE_PARTS,
    amount,
    part,
    sheets,
)
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal


def test_line_28_is_the_record_total_of_the_claims() -> None:
    assert part("pe428_line_28.yaml") == {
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


@pytest.mark.parametrize(
    ("fees", "line_28"),
    [((), "0"), (("400.00",), "400.00"), (("1500.00", "400.00"), "1400.00")],
)
def test_line_28_adds_the_claims(fees: tuple[str, ...], line_28: str) -> None:
    (sheet,) = sheets(*fees)[PE428]

    assert amount(sheet, LINE_28) == D(line_28)


def test_the_line_28_kind_is_unchanged_and_the_input_part_is_gone() -> None:
    kind = prince_edward_island_kinds().kind(LINE_28)

    assert kind is PE428_CHILDRENS_WELLNESS_TAX_CREDIT_LINE_28
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert not (PE_PARTS / "pe428_line_28_input.yaml").exists()
