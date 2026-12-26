"""SK428 (2025) line 16, the amount for an eligible dependant, and its place in line 20.

Form text (Form SK428, CRA 5008-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") (maximum $19,491) =". Line 16 is line 14 less line 15, not below 0, held to
the printed maximum. A blank line 15 (no dependant net income) is no claim, so line 16 is blank and
line 20 reads it as 0.

Line 16 is not credited together with line 13: a partner net income and a dependant net income that
both leave an amount (each below 21,440.00) are refused, as federal Schedule 5 line 30400 refuses
both of its amounts. Either alone is credited.

Hand-computed: net income 0 gives 21,440.00 less 0, held to 19,491.00; 1,949.00 gives 19,491.00;
10,000.00 gives 11,440.00; 21,440.00 and more gives 0.00; a loss of 500.00 gives 21,940.00, held to
19,491.00. Line 20 adds line 16 to line 9 (19,491.00).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputBelowBoundError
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
    "sk428_credits_line_14.yaml",
    "sk428_credits_line_15.yaml",
    "sk428_credits_line_16.yaml",
    "sk428_credits_line_19.yaml",
    "sk428_credits_line_20.yaml",
)
LINE_16 = "ca-sk/sk428_eligible_dependant_amount_line_16"
LINE_20 = "ca-sk/sk428_credits_subtotal_line_20"
EXPORTS = (LINE_16, LINE_20)


def _sheet(tmp_path: Path, dependant: str | None, partner: str | None = None) -> Worksheet:
    kinds = saskatchewan_kinds()
    given: tuple[Artifact[Decimal] | Artifact[int], ...] = ()
    if dependant is not None:
        given += (Artifact(kinds.kind("ca/eligible_dependant_net_income_line_4"), D(dependant)),)
    if partner is not None:
        given += (
            Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)),
            Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        )
    return s.sheet(tmp_path, "70000", LINES, EXPORTS, given)


@pytest.mark.parametrize(
    ("dependant", "line_16", "line_20"),
    [
        ("0", "19491.00", "38982.00"),
        ("1949", "19491.00", "38982.00"),
        ("10000", "11440.00", "30931.00"),
        ("21440", "0.00", "19491.00"),
        ("25000", "0.00", "19491.00"),
        ("-500", "19491.00", "38982.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_held_to_the_printed_maximum(
    tmp_path: Path, dependant: str, line_16: str, line_20: str
) -> None:
    sheet = _sheet(tmp_path, dependant)

    assert s.value(sheet, LINE_16) == D(line_16)
    assert s.value(sheet, LINE_20) == D(line_20)


def test_no_dependant_net_income_is_no_claim_and_line_20_is_line_9_alone(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, None)

    assert sheet.get(saskatchewan_kinds().kind(LINE_16)).is_blank
    assert s.value(sheet, LINE_20) == D("19491.00")


@pytest.mark.parametrize(
    ("dependant", "partner"), [("17000", "0"), ("0", "17000"), ("21439", "21439")]
)
def test_both_amounts_claimed_is_refused(tmp_path: Path, dependant: str, partner: str) -> None:
    with pytest.raises(InputBelowBoundError):
        _sheet(tmp_path, dependant, partner)


@pytest.mark.parametrize(
    ("dependant", "partner", "line_20"),
    [("17000", "21440", "23931.00"), ("21440", "17000", "23931.00"), ("17000", None, "23931.00")],
)
def test_one_amount_alone_is_credited(
    tmp_path: Path, dependant: str, partner: str | None, line_20: str
) -> None:
    assert s.value(_sheet(tmp_path, dependant, partner), LINE_20) == D(line_20)


def test_the_claim_check_steps_follow_the_line_16_box() -> None:
    part: Any = yaml.safe_load((s.SK_PARTS / "sk428_credits_line_16.yaml").read_text("utf-8"))

    assert part["form"] == {"name": "ca-sk/sk428_credits"}
    assert part["capabilities"][-3:] == [
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca/schedule_5_line_30400_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-sk/sk428_spouse_amount_line_13",
                    "ca-sk/sk428_eligible_dependant_amount_line_16",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 16 may be claimed beside line 13",
            "params": {"minimum": "ca/schedule_5_line_30400_claim_allowed_minimum"},
            "consumes": {"count": "ca-sk/sk428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-sk/cent_rounding"},
            "consumes": {
                "amount": "ca-sk/sk428_eligible_dependant_amount_line_16",
                "count": "ca-sk/sk428_eligible_dependant_claim_allowed_checked",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca-sk/sk428_eligible_dependant_amount_allowed"},
        },
    ]
