"""NS428 (2025) line 16, the amount for an eligible dependant.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15
(if negative, enter "0") (maximum $11,744) =". Built as ON428 line 16 is: line 14 less line 15, not
below 0, then the lesser of that and the printed maximum. A blank line 15 (no dependant net income)
is no claim, so line 16 is blank.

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
from tests.jurisdictions.ca_ns.ns428_tax_support import part as s_part

D = Decimal
LINE_16 = "ca-ns/ns428_eligible_dependant_amount_copied_line_16"
NEEDS = (
    "ns428_eligible_dependant.yaml",
    "ns428_line_14.yaml",
    "ns428_line_15.yaml",
    "ns428_line_16.yaml",
    "ns428_line_16_copy.yaml",
)


def _line_16(tmp_path: Path, dependant: str | None) -> Any:
    given: tuple[Artifact[Any], ...] = ()
    if dependant is not None:
        given = (
            Artifact(
                artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant)
            ),
        )
    return s.sheet(tmp_path, "70000", NEEDS, (LINE_16,), given).get(s.kind(LINE_16))


@pytest.mark.parametrize(
    ("dependant", "expected"),
    [
        ("0", "11744.00"),
        ("5000", "7618.00"),
        ("12618", "0.00"),
        ("20000", "0.00"),
        ("-500", "11744.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_held_to_the_printed_maximum(
    tmp_path: Path, dependant: str, expected: str
) -> None:
    assert _line_16(tmp_path, dependant).value == D(expected)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(tmp_path: Path) -> None:
    assert _line_16(tmp_path, None).is_blank


def test_the_copy_is_one_titled_record_total_of_the_split_forms_line_16() -> None:
    assert s_part("ns428_line_16_copy.yaml")["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant, line 58160",
            "unit": "ca/cad",
            "consumes": {
                "records": "ca-ns/ns428_eligible_dependant.ns428_eligible_dependant_amount_line_16"
            },
            "blank": {"records": {"ca-ns/ns428_eligible_dependant_amount_line_16": "pass_on"}},
            "produces": {"output": LINE_16},
        }
    ]


def test_the_kinds_are_the_declared_ones() -> None:
    assert s.kind(LINE_16) is ns_catalog.NS428_ELIGIBLE_DEPENDANT_AMOUNT_COPIED_LINE_16
    assert (
        s.kind("ca-ns/ns428_eligible_dependant_amount_line_16")
        is ns_catalog.NS428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16
    )
    assert (
        s.kind("ca-ns/ns428_eligible_dependant_amount_before_maximum_line_16")
        is ns_catalog.NS428_ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_MAXIMUM_LINE_16
    )
    assert (
        s.kind("ca-ns/eligible_dependant_amount_maximum")
        is ns_catalog.ELIGIBLE_DEPENDANT_AMOUNT_MAXIMUM
    )
