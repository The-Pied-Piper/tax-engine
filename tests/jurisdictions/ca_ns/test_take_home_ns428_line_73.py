"""NS428 (2025) line 73, the reduction for an eligible dependant claimed on line 58160.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 73 and line 61990: Reduction for an
eligible dependant claimed on line 58160 Claim $300". The guide (5003-PC): "Claim $300 if you
claimed an amount for an eligible dependant on line 58160 of your Form NS428. ... You cannot claim
this amount if you have claimed an amount on line 72."

Hand-computed: a dependant net income of 5,000 leaves line 16 at 7,618.00, so line 73 is 300.00; a
dependant net income of 12,618 or more leaves line 16 at 0.00, so line 73 is 0.00; no dependant net
income is no claim, 0.00. A partner on line 72 beside an eligible dependant amount is refused.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.errors import InputBelowBoundError
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

DEPENDANT = "ca/eligible_dependant_net_income_line_4"
PARTNER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_16 = "ca-ns/ns428_eligible_dependant_amount_copied_line_16"
BEFORE_CHECK = "ca-ns/ns428_low_income_reduction_dependant_before_check_line_73"
MOST = "ca-ns/ns428_low_income_reduction_dependant_most_line_73"


@pytest.mark.parametrize(
    ("given", "line_73"),
    [
        ({DEPENDANT: "5000"}, "300.00"),
        ({DEPENDANT: "0"}, "300.00"),
        ({DEPENDANT: "12618"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_73_is_300_when_line_16_is_claimed(
    tmp_path: Path, given: dict[str, str], line_73: str
) -> None:
    assert str(s.line(tmp_path, "70000", s.LINE_73, given)) == line_73


def test_line_73_is_refused_beside_a_claim_on_line_72(tmp_path: Path) -> None:
    given = {DEPENDANT: "12617", PARTNER: "1", "ca/spouse_net_income_line_4": "0"}

    # Schedule 5 refuses the dependant claim of a filer with a partner before line 73 is reached.
    with pytest.raises(InputBelowBoundError, match="eligible_dependant_claim_allowed"):
        s.line(tmp_path, "70000", s.LINE_73, given)


def test_the_part_is_two_untitled_helper_steps_and_the_titled_line() -> None:
    assert s.part("ns428_line_73.yaml")["capabilities"] == [
        {
            "name": "core/amount_by_band",
            "title": "Reduction for an eligible dependant, before the line 72 check",
            "unit": "ca/cad",
            "params": {"table": "ca-ns/low_income_reduction_dependant_gate"},
            "consumes": {"base": LINE_16},
            "blank": {"base": "0"},
            "produces": {"output": BEFORE_CHECK},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Most the reduction for an eligible dependant may be, less line 72",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"amount": BEFORE_CHECK, "less": s.LINE_72},
            "produces": {"output": MOST},
        },
        {
            "name": "core/at_most",
            "title": "Reduction for an eligible dependant claimed on line 58160",
            "reference": "73",
            "unit": "ca/cad",
            "consumes": {"amount": BEFORE_CHECK, "bound": MOST},
            "produces": {"output": s.LINE_73},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_73)

    assert kind is ns_catalog.NS428_LOW_INCOME_REDUCTION_DEPENDANT_LINE_73
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
