"""NS428 (2025) line 70: the amounts from line 69 of columns 1 and 2, added.

Form text (Form NS428, CRA 5003-C, 5003-c-25e.txt): "Line 70: Add the amounts from line 69 of
columns 1 and 2. Enter this amount on line 79. Adjusted family income". Column 2 is the partner's,
blank when no partner net income is given, and is then read as 0, so a filer with no partner has
line 70 equal to line 69 of column 1 (the figures line 81 already asserts for salary-only filers).

Hand-computed at a salary of 20,000: column 1 is 19,835.00 (the salary less the CPP deduction of
165.00); a partner net income of 5,000.00 and a partner RDSP income of 250.25 leave column 2 at
4,749.75, so line 70 is 24,584.75.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

D = Decimal


def test_line_70_adds_line_69_of_both_columns(tmp_path: Path) -> None:
    given = {s.PARTNER_NET_INCOME: "5000.00", s.INPUTS["spouse_rdsp_income"]: "250.25"}

    assert s.line(tmp_path, "20000", s.LINE_69_C2, given) == D("4749.75")
    assert s.line(tmp_path, "20000", s.LINE_70, given) == D("24584.75")


def test_a_filer_with_no_partner_has_line_70_equal_to_line_69_of_column_1(tmp_path: Path) -> None:
    assert s.is_blank(tmp_path, "20000", s.LINE_69_C2)
    assert s.line(tmp_path, "20000", s.LINE_70) == D("19835.00")


def test_line_70_is_one_titled_sum_reading_a_blank_column_2_as_0() -> None:
    assert s.part("ns428_line_70.yaml") == {
        "form": {"name": "ca-ns/ns428"},
        "capabilities": [
            {
                "name": "core/sum",
                "title": "Adjusted family income",
                "reference": "70",
                "unit": "ca/cad",
                "params": {"rounding": "ca-ns/cent_rounding"},
                "consumes": {"parts": [s.LINE_69, s.LINE_69_C2]},
                "blank": {s.LINE_69_C2: "0"},
                "produces": {"output": s.LINE_70},
            }
        ],
    }


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(s.LINE_70)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert kind is ns_catalog.NS428_ADJUSTED_FAMILY_INCOME_LINE_70
