"""NS428 (2025) line 13, the spouse or common-law partner amount.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 13 and line 58120: Line 11 minus line 12
(if negative, enter "0") (maximum $11,744) =". Built as ON428 line 13 is: line 11 less line 12, not
below 0, then the lesser of that and the printed maximum. A blank line 12 (no partner net income) is
no claim, so line 13 is blank.

Hand-computed: net income 0 gives 12,618.00 less 874.00, which is 11,744.00; 5,000 gives 7,618.00;
12,618 and more gives 0.00; a loss of 500 gives 11,744.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.artifact import Artifact
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_ns import ns428_credits_support as s

D = Decimal
LINE_13 = "ca-ns/ns428_spouse_amount_line_13"
NEEDS = ("ns428_line_11.yaml", "ns428_line_12.yaml", "ns428_line_13.yaml")


def _line_13(tmp_path: Path, partner: str | None) -> Any:
    given: tuple[Artifact[Any], ...] = ()
    if partner is not None:
        given = (
            Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)),
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        )
    return s.sheet(tmp_path, "70000", NEEDS, (LINE_13,), given).get(s.kind(LINE_13))


@pytest.mark.parametrize(
    ("partner", "expected"),
    [
        ("0", "11744.00"),
        ("5000", "7618.00"),
        ("12618", "0.00"),
        ("20000", "0.00"),
        ("-500", "11744.00"),
    ],
)
def test_line_13_is_line_11_less_line_12_held_to_the_printed_maximum(
    tmp_path: Path, partner: str, expected: str
) -> None:
    assert _line_13(tmp_path, partner).value == D(expected)


def test_line_13_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    assert _line_13(tmp_path, None).is_blank


def test_the_kinds_are_the_declared_ones() -> None:
    assert s.kind(LINE_13) is ns_catalog.NS428_SPOUSE_AMOUNT_LINE_13
    assert (
        s.kind("ca-ns/ns428_spouse_amount_before_maximum_line_13")
        is ns_catalog.NS428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_13
    )
    assert s.kind("ca-ns/spouse_amount_maximum") is ns_catalog.SPOUSE_AMOUNT_MAXIMUM
