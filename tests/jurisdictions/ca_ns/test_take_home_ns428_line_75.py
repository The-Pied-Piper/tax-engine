"""NS428 (2025) lines 75 and 76, the dependent children reduction and the reductions added.

Form text (Form NS428, CRA 5003-C): "Line 75: Number of dependent children (do not include a child
claimed on line 73) Line 60999 multiplied by $165 =" and "Line 76: Line 74 plus line 75 =".

Box A is the optional count; the printed $165 is the `ca-ns/dependent_children_amount_line_75`
dataset taken through core/credit_amount, core/multiply gives box B and core/sum adds it to line 74
(300.00). Hand figures: 2 children are 330.00, so line 76 is 630.00 and the low-income tax
reduction of line 84 at a salary of 20,000 (line 83 is 241.75, as the 58.25 of the basic reduction
alone shows) is 630.00 less 241.75, 388.25.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

D = Decimal


@pytest.mark.parametrize(
    ("given", "line_75", "line_76"),
    [
        ({}, "0.00", "300.00"),
        ({s.LINE_75_INPUT: "1"}, "165.00", "465.00"),
        ({s.LINE_75_INPUT: "2"}, "330.00", "630.00"),
    ],
)
def test_line_75_is_the_count_times_165_and_line_76_adds_it_to_line_74(
    tmp_path: Path, given: dict[str, str], line_75: str, line_76: str
) -> None:
    exports = (s.LINE_75_AMOUNT, s.LINE_75, s.LINE_76, s.LINE_84)
    worksheet = s.sheet(tmp_path, "20000", exports, given)

    assert s.value(worksheet, s.LINE_75_AMOUNT) == D("165.00")
    assert s.value(worksheet, s.LINE_75) == D(line_75)
    assert s.value(worksheet, s.LINE_76) == D(line_76)


def test_line_84_reads_line_76(tmp_path: Path) -> None:
    given = {s.LINE_75_INPUT: "2"}

    assert s.line(tmp_path, "20000", s.LINE_84, given) == D("388.25")


def test_the_parts_are_the_amount_step_the_product_step_and_the_sum_step() -> None:
    assert s.part("ns428_line_75_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": s.LINE_75_AMOUNT},
            "produces": {"output": s.LINE_75_AMOUNT},
        }
    ]
    assert s.part("ns428_line_75.yaml")["capabilities"] == [
        {
            "name": "core/multiply",
            "reference": "75 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"multiplicand": s.LINE_75_INPUT, "multiplier": s.LINE_75_AMOUNT},
            "produces": {"output": s.LINE_75},
        }
    ]
    assert s.part("ns428_line_76.yaml")["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "76",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"parts": [s.LINE_74, s.LINE_75]},
            "produces": {"output": s.LINE_76},
        }
    ]


def test_the_input_is_an_optional_count_read_as_0() -> None:
    (declaration,) = s.part("ns428_line_75_input.yaml")["inputs"]

    assert declaration["name"] == s.LINE_75_INPUT
    assert declaration["reference"] == "75 box A"
    assert declaration["required"] is False
    assert declaration["default"] == "0"


def test_the_kinds_are_registered_non_negative_amount_kinds() -> None:
    kinds = nova_scotia_kinds()

    assert kinds.kind(s.LINE_75_INPUT) is ns_catalog.NS428_DEPENDENT_CHILDREN_NUMBER_LINE_75
    assert kinds.kind(s.LINE_75_AMOUNT) is ns_catalog.NS428_DEPENDENT_CHILDREN_AMOUNT_LINE_75
    assert kinds.kind(s.LINE_75) is ns_catalog.NS428_DEPENDENT_CHILDREN_REDUCTION_LINE_75
    assert kinds.kind(s.LINE_76) is ns_catalog.NS428_LOW_INCOME_REDUCTION_LINE_76
    for identifier in (s.LINE_75_INPUT, s.LINE_75_AMOUNT, s.LINE_75, s.LINE_76):
        assert isinstance(kinds.kind(identifier), AmountKind)
        assert non_negative(kinds.kind(identifier))
