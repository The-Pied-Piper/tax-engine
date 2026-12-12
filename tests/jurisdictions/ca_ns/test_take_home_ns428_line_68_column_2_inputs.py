"""NS428 (2025) line 68, column 2: the partner's two inputs.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt line 68): "Total of the UCCB income (line 11700
of the return) and the RDSP income (line 12500 of the return) ... Column 2 Your spouse or
common-law partner".
The partner's return is not ours, so each printed partner figure is an input of this form. Both are
optional with no default and whole cents: a request that leaves one out is blank, which the
column 2 total of line 68 reads as 0.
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


def test_the_part_declares_only_the_two_optional_column_2_inputs() -> None:
    part = s.part("ns428_line_68_column_2_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-ns/ns428"}
    assert part["inputs"] == [
        {
            "name": s.LINE_68_C2_A,
            "title": "Spouse or common-law partner's UCCB income",
            "reference": "68 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": ("Line 68, column 2: the UCCB income (line 11700 of the return)"),
        },
        {
            "name": s.LINE_68_C2_B,
            "title": "Spouse or common-law partner's RDSP income",
            "reference": "68 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": ("Line 68, column 2: the RDSP income (line 12500 of the return)"),
        },
    ]


@pytest.mark.parametrize(
    ("identifier", "constant"),
    [
        (s.LINE_68_C2_A, ns_catalog.NS428_UCCB_INCOME_LINE_11700_COLUMN_2),
        (s.LINE_68_C2_B, ns_catalog.NS428_RDSP_INCOME_LINE_12500_COLUMN_2),
    ],
)
def test_the_kinds_are_registered_non_negative_amount_kinds(
    identifier: str, constant: AmountKind
) -> None:
    kind = nova_scotia_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert kind is constant


def test_a_request_that_leaves_out_both_inputs_has_no_figure_of_its_own(tmp_path: Path) -> None:
    assert s.line(tmp_path, "20000", s.LINE_68_C2) == Decimal("0.00")
