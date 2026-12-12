"""NS428 (2025) line 75, the dependent children reduction (box B).

Form text (Form NS428, CRA 5003-C): "Line 75: Number of dependent children (do not include a child
claimed on line 73) Line 60999 multiplied by $165 =".

Box A is the optional count, the printed $165 is the amount step, and core/multiply gives box B.
Hand figures: 1 child is 165.00, 2 children 330.00, none 0.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

D = Decimal


@pytest.mark.parametrize(
    ("given", "line_75"),
    [({}, "0.00"), ({s.LINE_75_INPUT: "1"}, "165.00"), ({s.LINE_75_INPUT: "2"}, "330.00")],
)
def test_line_75_is_the_count_times_165(
    tmp_path: Path, given: dict[str, str], line_75: str
) -> None:
    assert s.line(tmp_path, "20000", s.LINE_75, given) == D(line_75)


def test_the_part_is_one_times_count_step() -> None:
    assert s.part("ns428_line_75.yaml")["capabilities"] == [
        {
            "name": "core/times_count",
            "reference": "75 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"amount": s.LINE_75_AMOUNT, "count": s.LINE_75_INPUT},
            "produces": {"output": s.LINE_75},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_75)

    assert kind is ns_catalog.NS428_DEPENDENT_CHILDREN_REDUCTION_LINE_75
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_75_INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
