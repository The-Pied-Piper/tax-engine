"""SK428 (2025) line 18, the amount for dependent children born in 2007 or later (box B).

Form text (Form SK428, CRA 5008-C): "Line 18 and line 58210: Amount for dependent children born in
2007 or later (complete the chart on the last page) Number of children Line 58209 multiplied by
$7,704 =".

Box A is the optional count, the printed $7,704 is the amount step, and core/times_count gives box
B. Hand figures: 1 child is 7,704.00, 2 children 15,408.00, none 0.00. Line 20 adds it to line 9.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_sk.catalog as sk_catalog
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_sk import sk428_credits_support as s
from tests.jurisdictions.ca_sk.support import saskatchewan_kinds
from tests.kinds import non_negative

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
    "sk428_credits_line_16_claim_check.yaml",
    "sk428_credits_line_18_input.yaml",
    "sk428_credits_line_18_amount.yaml",
    "sk428_credits_line_18.yaml",
    "sk428_credits_line_19.yaml",
    "sk428_credits_line_20.yaml",
)
INPUT = "ca-sk/sk428_dependent_children_number_line_18"
AMOUNT = "ca-sk/dependent_children_amount_line_18"
LINE_18 = "ca-sk/sk428_dependent_children_amount_line_18"
LINE_20 = "ca-sk/sk428_credits_subtotal_line_20"


@pytest.mark.parametrize(
    ("children", "line_18"),
    [(None, "0.00"), (1, "7704.00"), (2, "15408.00")],
)
def test_line_18_is_the_count_times_7704_and_line_20_adds_it(
    tmp_path: Path, children: int | None, line_18: str
) -> None:
    given = () if children is None else (Artifact(saskatchewan_kinds().kind(INPUT), children),)
    sheet = s.sheet(tmp_path, "70000", LINES, (LINE_18, LINE_20), given)

    assert s.value(sheet, LINE_18) == D(line_18)
    assert s.value(sheet, LINE_20) == D("19491.00") + D(line_18)


def test_the_part_is_one_times_count_step() -> None:
    assert s.part("sk428_credits_line_18.yaml")["capabilities"] == [
        {
            "name": "core/times_count",
            "title": "Amount for dependent children born in 2007 or later",
            "reference": "18 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-sk/cent_rounding"},
            "consumes": {"amount": AMOUNT, "count": INPUT},
            "produces": {"output": LINE_18},
        }
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = saskatchewan_kinds().kind(LINE_18)

    assert kind is sk_catalog.SK428_DEPENDENT_CHILDREN_AMOUNT_LINE_18
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = saskatchewan_kinds().kind(INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
