"""NS428 (2025) line 12, the more of $874 and the spouse's or common-law partner's net income.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 12: Enter whichever is more: $874 or your
spouse's or common-law partner's net income from line 23600 of their return." The net income is the
figure Schedule 5 line 4 asks for, so line 12 reads Schedule 5's export
(`ca/schedule_5.spouse_net_income_line_4_if_spouse`) and never asks again; it is signed. The
$874 is the
`ca-ns/spouse_amount_income_floor` dataset. A request that gives no net income leaves line 12 blank,
which is no claim.

Hand-computed: net income 0, 874 and a loss of 500 give 874.00; 20,000.50 gives 20,000.50.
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
LINE_12 = "ca-ns/ns428_spouse_income_line_12"
NEEDS = ("ns428_line_12.yaml",)


def _line_12(tmp_path: Path, partner: str | None, spouse: int = 1) -> Any:
    given: tuple[Artifact[Any], ...] = ()
    if partner is not None:
        given = (
            Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)),
            Artifact(
                artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), spouse
            ),
        )
    return s.sheet(tmp_path, "70000", NEEDS, (LINE_12,), given).get(s.kind(LINE_12))


@pytest.mark.parametrize(
    ("partner", "expected"),
    [("0", "874"), ("874", "874"), ("-500", "874"), ("20000.50", "20000.50")],
)
def test_line_12_is_the_more_of_the_printed_floor_and_the_partner_net_income(
    tmp_path: Path, partner: str, expected: str
) -> None:
    assert _line_12(tmp_path, partner).value == D(expected)


def test_line_12_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    assert _line_12(tmp_path, None).is_blank


def test_line_12_is_blank_when_the_spouse_answer_is_not_1(tmp_path: Path) -> None:
    assert _line_12(tmp_path, "5000", spouse=0).is_blank


def test_the_kinds_are_the_declared_ones() -> None:
    assert s.kind(LINE_12) is ns_catalog.NS428_SPOUSE_INCOME_LINE_12
    assert s.kind("ca-ns/ns428_spouse_net_income") is ns_catalog.NS428_SPOUSE_NET_INCOME
    assert s.kind("ca-ns/spouse_amount_income_floor") is ns_catalog.SPOUSE_AMOUNT_INCOME_FLOOR
