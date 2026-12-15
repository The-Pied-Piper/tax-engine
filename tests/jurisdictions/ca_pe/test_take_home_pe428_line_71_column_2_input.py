"""PE428 (2025) line 71, column 2: the partner's input.

Form text (Form PE428, CRA 5002-C, confirmed 2026-12-15 from the text version):
"UCCB income: Line 71: Amount from line 11700 of the return (both columns)".
The partner's return is not ours, so the printed partner figure is an input of this form: optional,
no default, whole cents. A request that leaves it out is blank, which line 72 column 2 reads as 0.
"""

from __future__ import annotations

from pathlib import Path

import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe.catalog import PE428_UCCB_INCOME_LINE_71_COLUMN_2
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_pe.__file__).parent
    / "manifests"
    / "2025"
    / "pe428_line_71_column_2_input.yaml"
)
IDENTIFIER = "ca-pe/pe428_uccb_income_line_71_column_2"


def test_the_part_declares_only_the_one_optional_whole_cent_input() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-pe/pe428"},
        "inputs": [
            {
                "name": IDENTIFIER,
                "title": "Spouse or common-law partner's UCCB income",
                "reference": "71 (column 2)",
                "unit": "ca/cad",
                "required": False,
                "default": None,
                "whole_cents": True,
                "basis": (
                    "Line 71, column 2: the amount from line 11700 of the return (UCCB income)"
                ),
            }
        ],
    }


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(IDENTIFIER)

    assert kind is PE428_UCCB_INCOME_LINE_71_COLUMN_2
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
