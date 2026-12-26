"""NS428 (2025) line 74, the reductions added and capped at the printed maximum.

Form text (Form NS428, CRA 5003-C, confirmed 26 Nov 2026 from CRA's PDF): "Line 74: Add lines 71
to 73. (maximum $600)". Line 71 is the basic 300.00; a partner (line 72) or an eligible dependant
(line 73) each adds 300.00, so a filer with either has 600.00. Line 76 adds line 75 to it; line 78
(the amount from line 76) is a copy and has no step.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

PARTNER = "ca/spouse_or_common_law_partner_on_december_31"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"


@pytest.mark.parametrize(
    ("given", "line_74"),
    [
        ({}, "300.00"),
        ({PARTNER: "1", "ca/spouse_net_income_line_4": "0"}, "600.00"),
        ({DEPENDANT: "5000"}, "600.00"),
    ],
)
def test_line_74_adds_lines_71_to_73(tmp_path: Path, given: dict[str, str], line_74: str) -> None:
    assert str(s.line(tmp_path, "70000", s.LINE_74, given)) == line_74


def test_the_part_is_an_untitled_sum_then_the_capped_amount() -> None:
    assert s.part("ns428_line_74.yaml")["capabilities"] == [
        {
            "name": "core/sum",
            "title": "Lines 71 to 73 added",
            "unit": "ca/cad",
            "params": {"rounding": "ca-ns/cent_rounding"},
            "consumes": {"parts": [s.LINE_71, s.LINE_72, s.LINE_73]},
            "produces": {"output": s.LINE_74_BEFORE_MAXIMUM},
        },
        {
            "name": "core/capped_amount",
            "reference": "74",
            "unit": "ca/cad",
            "params": {"cap": "ca-ns/low_income_reduction_maximum"},
            "consumes": {"base": s.LINE_74_BEFORE_MAXIMUM},
            "produces": {"output": s.LINE_74},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_74)

    assert kind is ns_catalog.NS428_LOW_INCOME_REDUCTION_LINE_74
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
