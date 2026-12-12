"""NS428 (2025) line 72, the reduction for a spouse or common-law partner.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 72 and line 61970: Reduction for spouse or
common-law partner Claim $300". The guide (5003-PC): "Claim $300 if you had a spouse or common-law
partner on December 31, 2025." One core/amount_by_band step over line 12: any partner net income
gives a line 12 of at least 874.00, so line 72 is 300.00; no partner net income leaves line 12
blank, which is no claim, so line 72 is 0.00.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

LINE_12 = "ca-ns/ns428_spouse_income_line_12"
PARTNER = "ca/spouse_net_income_line_4"


@pytest.mark.parametrize(
    ("given", "line_72"),
    [({PARTNER: "0"}, "300.00"), ({PARTNER: "50000"}, "300.00"), ({}, "0.00")],
)
def test_line_72_is_300_with_a_partner_and_0_without(
    tmp_path: Path, given: dict[str, str], line_72: str
) -> None:
    assert str(s.line(tmp_path, "70000", s.LINE_72, given)) == line_72


def test_the_part_is_one_titled_amount_by_band_step() -> None:
    assert s.part("ns428_line_72.yaml")["capabilities"] == [
        {
            "name": "core/amount_by_band",
            "title": "Reduction for spouse or common-law partner",
            "reference": "72",
            "unit": "ca/cad",
            "params": {"table": "ca-ns/low_income_reduction_spouse_gate"},
            "consumes": {"base": LINE_12},
            "blank": {"base": "0"},
            "produces": {"output": s.LINE_72},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_72)

    assert kind is ns_catalog.NS428_LOW_INCOME_REDUCTION_SPOUSE_LINE_72
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
