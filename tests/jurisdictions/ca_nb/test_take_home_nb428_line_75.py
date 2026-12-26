"""NB428 (2025) line 75, the adjusted family income.

Form NB428 (CRA 5004-C, 5004-c-25e.txt): "Line 75: Add the amounts from line 74 of columns 1 and 2,
if any. Enter this amount on line 81". Figures are pinned end to end in
`end_to_end/test_return_low_income_reduction_partner.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nb
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nb.support import new_brunswick_kinds
from tests.kinds import non_negative

NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nb/nb428_tax"}


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((NB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_line_75_adds_line_74_of_both_columns() -> None:
    part = _part("nb428_line_75.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/sum",
            "title": "Adjusted family income",
            "reference": "75",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nb/nb428_adjusted_family_income_line_74",
                    "ca-nb/nb428_spouse_adjusted_family_income_line_74",
                ]
            },
            "produces": {"output": "ca-nb/nb428_adjusted_family_income_line_75"},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = new_brunswick_kinds().kind("ca-nb/nb428_adjusted_family_income_line_75")

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
