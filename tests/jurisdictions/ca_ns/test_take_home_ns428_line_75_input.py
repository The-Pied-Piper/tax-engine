"""NS428 (2025) line 75's input, the number of dependent children.

Form text (Form NS428, CRA 5003-C): "Line 75: Number of dependent children (do not include a child
claimed on line 73) Line 60999". A salary-only caller has none, so a request that leaves the line
out is read as 0 by the input's own default, and the step that reads it multiplies it.
"""

from __future__ import annotations

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative


def test_the_part_declares_only_the_line_75_input() -> None:
    part = s.part("ns428_line_75_input.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["inputs"] == [
        {
            "name": s.LINE_75_INPUT,
            "title": "Number of dependent children",
            "reference": "75 box A",
            "required": False,
            "default": "0",
            "basis": (
                "Reduction for dependent children born in 2007 or later. Line 75: Number of "
                "dependent children (do not include a child claimed on line 73)"
            ),
        }
    ]


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_75_INPUT)

    assert kind is ns_catalog.NS428_DEPENDENT_CHILDREN_NUMBER_LINE_75
    assert isinstance(kind, CountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_75_INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
