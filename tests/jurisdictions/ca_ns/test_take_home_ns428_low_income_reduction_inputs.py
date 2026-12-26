"""NS428 (2025) low-income tax reduction (lines 65 to 85): the optional prison answer.

Form text (guide 5003-PC, "Nova Scotia low-income tax reduction"): "You cannot claim the tax
reduction if, on December 31, 2025, you were confined to a prison or a similar institution for a
total of more than six months during 2025." A caller who leaves the answer out has it read as
blank, and the gate reads that blank as 0.
"""

from __future__ import annotations

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

PRISON = "ca-ns/ns428_confined_to_institution_line_78"


def test_the_part_declares_only_the_prison_input() -> None:
    part = s.part("ns428_low_income_reduction_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    (declared,) = part["inputs"]
    assert declared["name"] == PRISON
    assert declared["reference"] == "78"
    assert declared["required"] is False
    assert declared["default"] is None
    assert declared["basis"].startswith("You cannot claim the tax reduction if, on December 31")


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = nova_scotia_kinds().kind(PRISON)

    assert kind is ns_catalog.NS428_CONFINED_TO_INSTITUTION_LINE_78
    assert isinstance(kind, CountKind)
    assert non_negative(kind)
