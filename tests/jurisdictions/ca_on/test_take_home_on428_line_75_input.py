"""ON428 (2025) line 75's input, the number of dependent children.

Form text (Form ON428, CRA 5006-C): "Reduction for dependent children born in 2007 or later: Line 75
and line 60969: Number of dependent children multiplied by $544 =". A salary-only caller has none,
so a request that leaves the line out is read as 0 by the input's own default, and the step that
reads it multiplies it. The count is the filer's, whole children only.
"""

from __future__ import annotations

import pytest
import yaml

import tax_engine.jurisdictions.ca_on.catalog as on_catalog
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS
from tests.kinds import bundled_kinds, non_negative

LINE_75_INPUT = "ca-on/on428_dependent_children_number_line_75"


def test_the_part_declares_only_the_line_75_input() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_line_75_input.yaml").read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["inputs"] == [
        {
            "name": LINE_75_INPUT,
            "title": "Number of dependent children",
            "reference": "75 box A",
            "required": False,
            "default": "0",
            "basis": (
                "Reduction for dependent children born in 2007 or later: Line 75 and line 60969: "
                "Number of dependent children"
            ),
        }
    ]


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = bundled_kinds().kind(LINE_75_INPUT)

    assert kind is on_catalog.ON428_DEPENDENT_CHILDREN_NUMBER_LINE_75
    assert isinstance(kind, CountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = bundled_kinds().kind(LINE_75_INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
