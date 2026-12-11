"""SK428 (2025) lines 11 to 13, the spouse or common-law partner amount, and its place in line 20.

Form text (Form SK428, CRA 5008-c-25e.txt): "Line 11: Base amount 21,440.00"; "Line 12: Your
spouse's or common-law partner's net income from line 23600 of their return"; "Line 13 and line
58120: Line 11 minus line 12 (if negative, enter "0") (maximum $19,491) =". Line 12 reads Schedule
5's line 4 and never asks again; line 13 is line 11 less line 12, not below 0, held to the printed
maximum. A blank line 12 (no partner net income) is no claim, so line 13 is blank and line 20 reads
it as 0.

Hand-computed: net income 0 gives 21,440.00 less 0, held to 19,491.00; 1,949.00 gives 19,491.00;
10,000.00 gives 11,440.00; 21,440.00 and more gives 0.00; a loss of 500.00 gives 21,940.00, held to
19,491.00. Line 20 adds line 13 to line 9 (19,491.00).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_sk import sk428_credits_support as s
from tests.jurisdictions.ca_sk.support import saskatchewan_kinds

D = Decimal
LINES = (
    "sk428_credits_line_9.yaml",
    "sk428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "sk428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "sk428_credits_line_10.yaml",
    "sk428_credits_line_11.yaml",
    "sk428_credits_line_12.yaml",
    "sk428_credits_line_13.yaml",
    "sk428_credits_line_19.yaml",
    "sk428_credits_line_20.yaml",
)
BASE = "ca-sk/spouse_amount_base"
LINE_12 = "ca-sk/sk428_spouse_net_income_line_12"
LINE_13 = "ca-sk/sk428_spouse_amount_line_13"
LINE_20 = "ca-sk/sk428_credits_subtotal_line_20"
EXPORTS = (BASE, LINE_12, LINE_13, LINE_20)


def _sheet(tmp_path: Path, partner: str | None) -> Worksheet:
    kind = saskatchewan_kinds().kind("ca/spouse_net_income_line_4")
    given = () if partner is None else (Artifact(kind, D(partner)),)
    return s.sheet(tmp_path, "70000", LINES, EXPORTS, given)


def test_line_11_is_the_printed_base(tmp_path: Path) -> None:
    assert s.value(_sheet(tmp_path, "0"), BASE) == D("21440.00")


@pytest.mark.parametrize("partner", ["0", "20000.50", "-500"])
def test_line_12_is_the_partner_net_income_schedule_5_holds(tmp_path: Path, partner: str) -> None:
    assert s.value(_sheet(tmp_path, partner), LINE_12) == D(partner)


@pytest.mark.parametrize(
    ("partner", "line_13", "line_20"),
    [
        ("0", "19491.00", "38982.00"),
        ("1949", "19491.00", "38982.00"),
        ("10000", "11440.00", "30931.00"),
        ("21440", "0.00", "19491.00"),
        ("25000", "0.00", "19491.00"),
        ("-500", "19491.00", "38982.00"),
    ],
)
def test_line_13_is_line_11_less_line_12_held_to_the_printed_maximum(
    tmp_path: Path, partner: str, line_13: str, line_20: str
) -> None:
    sheet = _sheet(tmp_path, partner)

    assert s.value(sheet, LINE_13) == D(line_13)
    assert s.value(sheet, LINE_20) == D(line_20)


def test_no_partner_net_income_is_no_claim_and_line_20_is_line_9_alone(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, None)

    assert sheet.get(saskatchewan_kinds().kind(LINE_12)).is_blank
    assert sheet.get(saskatchewan_kinds().kind(LINE_13)).is_blank
    assert s.value(sheet, LINE_20) == D("19491.00")
