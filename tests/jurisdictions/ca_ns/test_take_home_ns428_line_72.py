"""NS428 (2025) line 72, the reduction for a spouse or common-law partner.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 72 and line 61970: Reduction for spouse or
common-law partner Claim $300". The guide (5003-PC): "Claim $300 if you had a spouse or common-law
partner on December 31, 2025." The T1's one yes or no answer for that (1 or 0, a blank read as 0)
is read once and the printed $300 is claimed by it: 300.00 with a partner, 0.00 without.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
COUNT = "ca-ns/ns428_spouse_or_common_law_partner_on_december_31"
AMOUNT = "ca-ns/low_income_reduction_spouse"


@pytest.mark.parametrize(
    ("given", "line_72"),
    [
        ({ANSWER: "1", "ca/spouse_net_income_line_4": "0"}, "300.00"),
        ({ANSWER: "0"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_72_is_300_with_a_partner_and_0_without(
    tmp_path: Path, given: dict[str, str], line_72: str
) -> None:
    assert str(s.line(tmp_path, "70000", s.LINE_72, given)) == line_72


def test_the_part_is_the_answer_the_printed_amount_and_their_product() -> None:
    assert s.part("ns428_line_72.yaml")["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": COUNT},
        },
        {
            "name": "core/credit_amount",
            "title": "Printed reduction for a spouse or common-law partner",
            "unit": "ca/cad",
            "params": {"amount": AMOUNT},
            "produces": {"output": AMOUNT},
        },
        {
            "name": "core/times_count",
            "title": "Reduction for spouse or common-law partner",
            "reference": "72",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"amount": AMOUNT, "count": COUNT},
            "produces": {"output": s.LINE_72},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_72)

    assert kind is ns_catalog.NS428_LOW_INCOME_REDUCTION_SPOUSE_LINE_72
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
