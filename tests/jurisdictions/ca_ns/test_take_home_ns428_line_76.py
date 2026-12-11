"""NS428 (2025) line 76, the reductions added.

Form text (Form NS428, CRA 5003-C): "Line 76: Line 74 plus line 75 =". One core/sum over line 74
(the basic 300.00) and line 75; line 78 is a copy and line 84 reads this line. Hand figures: 2
children make line 75 330.00 and line 76 630.00; at a salary of 20,000 line 83 is 241.75 (the
58.25 of the basic reduction alone shows it), so line 84 is 630.00 less 241.75, 388.25.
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
    ("given", "line_76"),
    [({}, "300.00"), ({s.LINE_75_INPUT: "1"}, "465.00"), ({s.LINE_75_INPUT: "2"}, "630.00")],
)
def test_line_76_adds_line_75_to_line_74(
    tmp_path: Path, given: dict[str, str], line_76: str
) -> None:
    assert s.line(tmp_path, "20000", s.LINE_76, given) == D(line_76)


def test_line_84_reads_line_76(tmp_path: Path) -> None:
    assert s.line(tmp_path, "20000", s.LINE_84, {s.LINE_75_INPUT: "2"}) == D("388.25")


def test_the_part_is_one_untitled_sum_step() -> None:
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


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_76)

    assert kind is ns_catalog.NS428_LOW_INCOME_REDUCTION_LINE_76
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
