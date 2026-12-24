"""NS428 (2025) line 15, the more of $874 and the dependant's net income.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 15: Enter whichever is more: $874 or your
dependant's net income from line 23600 of their return." The net income is the figure Schedule 5
line 30400 line 4 asks for, so line 15 reads Schedule 5's export
(`ca/schedule_5.eligible_dependant_net_income_line_4`) and never asks again; it is signed. The $874
is the `ca-ns/eligible_dependant_amount_income_floor` dataset. A request that gives no net income
leaves line 15 blank, which is no claim.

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
LINE_15 = "ca-ns/ns428_eligible_dependant_income_line_15"
FORM = "ca-ns/ns428_eligible_dependant"
NEEDS = (
    "ns428_eligible_dependant.yaml",
    "ns428_line_14.yaml",
    "ns428_line_15.yaml",
    "ns428_line_16.yaml",
    "ns428_line_16_copy.yaml",
)


def _line_15(tmp_path: Path, dependant: str | None) -> Any:
    given: tuple[Artifact[Any], ...] = ()
    if dependant is not None:
        given = (
            Artifact(
                artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant)
            ),
        )
    return s.sheet(
        tmp_path,
        "70000",
        NEEDS,
        ("ca-ns/ns428_eligible_dependant_amount_copied_line_16",),
        given,
        form=FORM,
    ).get(s.kind(LINE_15))


@pytest.mark.parametrize(
    ("dependant", "expected"),
    [("0", "874"), ("874", "874"), ("-500", "874"), ("20000.50", "20000.50")],
)
def test_line_15_is_the_more_of_the_printed_floor_and_the_partner_net_income(
    tmp_path: Path, dependant: str, expected: str
) -> None:
    assert _line_15(tmp_path, dependant).value == D(expected)


def test_line_15_is_blank_when_no_dependant_net_income_is_given(tmp_path: Path) -> None:
    assert _line_15(tmp_path, None).is_blank


def test_the_kinds_are_the_declared_ones() -> None:
    assert s.kind(LINE_15) is ns_catalog.NS428_ELIGIBLE_DEPENDANT_INCOME_LINE_15
    assert (
        s.kind("ca-ns/ns428_eligible_dependant_net_income")
        is ns_catalog.NS428_ELIGIBLE_DEPENDANT_NET_INCOME
    )
    assert (
        s.kind("ca-ns/eligible_dependant_amount_income_floor")
        is ns_catalog.ELIGIBLE_DEPENDANT_AMOUNT_INCOME_FLOOR
    )
