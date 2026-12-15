"""NL428 (2025) line 89, column 2: the partner's two inputs.

Form text (Form NL428, CRA 5001-C, 5001-c-25e.txt line 89): "Total of the universal child care
benefit (UCCB) repayment (line 21300 of the return) and the registered disability savings plan
(RDSP) income repayment (included on line 23200 of the return)" ... "Column 2 Your spouse or
common-law partner".
The partner's return is not ours, so each printed partner figure is an input of
this form. Both are optional with no default and whole cents: a request that leaves one out is
blank, which the column 2 total of line 89 reads as 0 (figures: the end to end test of the
adjusted family income).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nl
import tax_engine.jurisdictions.ca_nl.catalog as nl_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nl.support import newfoundland_kinds
from tests.kinds import non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_nl.__file__).parent
    / "manifests"
    / "2025"
    / "nl428_line_89_column_2_inputs.yaml"
)
FIRST = "ca-nl/nl428_uccb_repayment_line_21300_column_2"
SECOND = "ca-nl/nl428_rdsp_income_repayment_line_23200_column_2"


def test_the_part_declares_only_the_two_optional_column_2_inputs() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-nl/nl428"}
    assert part["inputs"] == [
        {
            "name": FIRST,
            "title": "Spouse or common-law partner's UCCB repayment",
            "reference": "89 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": (
                "Line 89, column 2: the universal child care benefi"
                "t (UCCB) repayment (line 21300 of the return)"
            ),
        },
        {
            "name": SECOND,
            "title": "Spouse or common-law partner's RDSP income repayment",
            "reference": "89 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": (
                "Line 89, column 2: the registered disability savin"
                "gs plan (RDSP) income repayment (included on line 23200 of the return)"
            ),
        },
    ]


@pytest.mark.parametrize(
    ("identifier", "constant"),
    [
        (FIRST, nl_catalog.NL428_UCCB_REPAYMENT_LINE_21300_COLUMN_2),
        (SECOND, nl_catalog.NL428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2),
    ],
)
def test_the_kinds_are_registered_non_negative_amount_kinds(
    identifier: str, constant: AmountKind
) -> None:
    kind = newfoundland_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert kind is constant
