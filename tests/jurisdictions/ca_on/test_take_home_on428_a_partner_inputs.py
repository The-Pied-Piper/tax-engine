"""ON428-A (2025) Part B lines 22, 23, 25 and 26: the partner's inputs.

Form text (Schedule ON428-A, CRA 5006-A-25E): line 22 "Amount from line 21300 of your spouse's or
common-law partner's return"; line 23 "Amount of RDSP income repayment included on line 23200 of
your spouse's or common-law partner's return"; line 25 "Amount from line 11700 of your spouse's or
common-law partner's return"; line 26 "Amount of RDSP income included on line 12500 of your
spouse's or common-law partner's return". The partner's return is not ours, so each printed
figure is an input of this form: optional, no default, whole cents. A request that leaves one out
is blank, which line 24 or line 27 reads as 0.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_on.catalog import (
    LIFT_SPOUSE_RDSP_INCOME_LINE_26,
    LIFT_SPOUSE_RDSP_REPAYMENT_LINE_23,
    LIFT_SPOUSE_UCCB_INCOME_LINE_25,
    LIFT_SPOUSE_UCCB_REPAYMENT_LINE_22,
)
from tests.kinds import bundled_kinds, non_negative

MANIFESTS = (
    Path(__file__).parents[3]
    / "src"
    / "tax_engine"
    / "jurisdictions"
    / "ca_on"
    / "manifests"
    / "2025"
)

INPUTS = [
    (
        "22",
        LIFT_SPOUSE_UCCB_REPAYMENT_LINE_22,
        "Spouse or common-law partner's UCCB repayment",
        "Amount from line 21300 of your spouse's or common-law partner's return",
    ),
    (
        "23",
        LIFT_SPOUSE_RDSP_REPAYMENT_LINE_23,
        "Spouse or common-law partner's RDSP income repayment",
        "Amount of RDSP income repayment included on line 23200 of your spouse's or "
        "common-law partner's return",
    ),
    (
        "25",
        LIFT_SPOUSE_UCCB_INCOME_LINE_25,
        "Spouse or common-law partner's UCCB income",
        "Amount from line 11700 of your spouse's or common-law partner's return",
    ),
    (
        "26",
        LIFT_SPOUSE_RDSP_INCOME_LINE_26,
        "Spouse or common-law partner's RDSP income",
        "Amount of RDSP income included on line 12500 of your spouse's or common-law partner's "
        "return",
    ),
]


@pytest.mark.parametrize(("line", "kind", "title", "basis"), INPUTS)
def test_the_part_declares_only_the_one_optional_whole_cent_input(
    line: str, kind: AmountKind, title: str, basis: str
) -> None:
    part = yaml.safe_load((MANIFESTS / f"on428_a_line_{line}_input.yaml").read_text("utf-8"))

    assert part == {
        "form": {"name": "ca-on/on428_a"},
        "inputs": [
            {
                "name": kind.identifier,
                "title": title,
                "reference": line,
                "unit": "ca/cad",
                "required": False,
                "default": None,
                "whole_cents": True,
                "basis": f"Line {line}: {basis}",
            }
        ],
    }


@pytest.mark.parametrize(("line", "kind", "title", "basis"), INPUTS)
def test_the_kind_is_a_registered_non_negative_amount_kind(
    line: str, kind: AmountKind, title: str, basis: str
) -> None:
    assert bundled_kinds().kind(kind.identifier) is kind
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
