"""NB428 (2025) line 71, column 2: the partner's two inputs.

Form text (Form NB428, CRA 5004-C, 5004-c-25e.txt line 71): "UCCB repayment (line 21300) and RDSP
income repayment (in line 23200)", Column 2 "Your spouse or common-law partner". The partner's
return is not ours, so each printed partner figure is an input of this form. Both are optional
with no default and whole cents: a request that leaves one out is blank, which the column 2 total
of line 71 reads as 0. Figures are pinned end to end in
`end_to_end/test_return_low_income_reduction_partner.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nb
import tax_engine.jurisdictions.ca_nb.catalog as nb_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nb.support import new_brunswick_kinds
from tests.kinds import non_negative

NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
LINE_A = "ca-nb/nb428_uccb_repayment_line_21300_column_2"
LINE_B = "ca-nb/nb428_rdsp_income_repayment_line_23200_column_2"


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NB_PARTS / "nb428_line_71_column_2_inputs.yaml").read_text())
    assert isinstance(part, dict)
    return part


def test_the_part_declares_only_the_two_optional_column_2_inputs() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-nb/nb428_tax"}
    assert part["inputs"] == [
        {
            "name": LINE_A,
            "title": "Spouse or common-law partner's UCCB repayment",
            "reference": "71 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": (
                "Line 71, column 2: the universal child care benefit (UCCB) repayment "
                "(line 21300 of the return)"
            ),
        },
        {
            "name": LINE_B,
            "title": "Spouse or common-law partner's RDSP income repayment",
            "reference": "71 (column 2)",
            "unit": "ca/cad",
            "required": False,
            "default": None,
            "whole_cents": True,
            "basis": (
                "Line 71, column 2: the registered disability savings plan (RDSP) income "
                "repayment (included on line 23200 of the return)"
            ),
        },
    ]


@pytest.mark.parametrize(
    ("identifier", "constant"),
    [
        (LINE_A, nb_catalog.NB428_UCCB_REPAYMENT_LINE_21300_COLUMN_2),
        (LINE_B, nb_catalog.NB428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2),
    ],
)
def test_the_kinds_are_registered_non_negative_amount_kinds(
    identifier: str, constant: AmountKind
) -> None:
    kind = new_brunswick_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert kind is constant
