"""SK428 (2025) line 18's input, the number of children (box A).

Form text (Form SK428, CRA 5008-C): "Line 18 and line 58210: Amount for dependent children born in
2007 or later (complete the chart on the last page) Number of children Line 58209". A salary-only
caller has none, so a request that leaves the line out is read as 0 by the input's own default, and
the step that reads it multiplies it.
"""

from __future__ import annotations

import tax_engine.jurisdictions.ca_sk.catalog as sk_catalog
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_sk import sk428_credits_support as s
from tests.jurisdictions.ca_sk.support import saskatchewan_kinds
from tests.kinds import non_negative

INPUT = "ca-sk/sk428_dependent_children_number_line_18"


def test_the_part_declares_only_the_line_18_input() -> None:
    part = s.part("sk428_credits_line_18_input.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-sk/sk428_credits"}
    assert part["inputs"] == [
        {
            "name": INPUT,
            "title": "Number of children",
            "reference": "18 box A",
            "required": False,
            "default": "0",
            "basis": (
                "Amount for dependent children born in 2007 or later. Line 18: Number of "
                "children Line 58209"
            ),
        }
    ]


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = saskatchewan_kinds().kind(INPUT)

    assert kind is sk_catalog.SK428_DEPENDENT_CHILDREN_NUMBER_LINE_18
    assert isinstance(kind, CountKind)
    assert non_negative(kind)
