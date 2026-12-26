"""SK428 (2025) line 18, the amount for dependent children born in 2007 or later (box B), with its
input (box A) and the printed $7,704 (the amount step).

Form text (Form SK428, CRA 5008-C): "Line 18 and line 58210: Amount for dependent children born in
2007 or later (complete the chart on the last page) Number of children Line 58209 multiplied by
$7,704 =".

Box A is the optional count, the printed $7,704 is the amount step, and core/times_count gives box
B. Hand figures: 1 child is 7,704.00, 2 children 15,408.00, none 0.00. Line 20 adds it to line 9.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_sk.catalog as sk_catalog
from tax_engine.adapters.text import read_artifact
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InvalidTextError
from tax_engine.domain.kinds import AmountKind, CountKind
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


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((s.SK_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _lines(tmp_path: Path, children: str | None) -> tuple[Decimal, Decimal, Decimal]:
    given = () if children is None else (Artifact(saskatchewan_kinds().kind(INPUT), int(children)),)
    sheet = s.sheet(tmp_path, "70000", LINES, (AMOUNT, LINE_18, LINE_20), given)
    return s.value(sheet, AMOUNT), s.value(sheet, LINE_18), s.value(sheet, LINE_20)


@pytest.mark.parametrize(
    ("children", "line_18"),
    [(None, "0.00"), ("1", "7704.00"), ("2", "15408.00")],
)
def test_line_18_is_the_count_times_7704_and_line_20_adds_it(
    tmp_path: Path, children: str | None, line_18: str
) -> None:
    amount, got, line_20 = _lines(tmp_path, children)

    assert amount == D("7704.00")
    assert got == D(line_18)
    assert line_20 == D("19491.00") + D(line_18)


def test_the_input_part_declares_only_the_line_18_count() -> None:
    part = _part("sk428_credits_line_18_input.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-sk/sk428_credits"}
    assert part["inputs"] == [
        {
            "name": INPUT,
            "title": "Number of children",
            "reference": "18 box A",
            "required": False,
            "default": "0",
            "basis": (
                "Amount for dependent children born in 2007 or later. Line 18: Number of "
                "children Line 58209"
            ),
        }
    ]


def test_the_amount_part_is_one_credit_amount_step() -> None:
    assert _part("sk428_credits_line_18_amount.yaml")["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Amount for each dependent child",
            "unit": "ca/cad",
            "params": {"amount": AMOUNT},
            "produces": {"output": AMOUNT},
        }
    ]


def test_the_line_part_is_one_times_count_step() -> None:
    assert _part("sk428_credits_line_18.yaml")["capabilities"] == [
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


def test_the_kinds_are_registered_and_non_negative() -> None:
    kinds = saskatchewan_kinds()

    assert kinds.kind(INPUT) is sk_catalog.SK428_DEPENDENT_CHILDREN_NUMBER_LINE_18
    assert kinds.kind(AMOUNT) is sk_catalog.SK428_DEPENDENT_CHILDREN_AMOUNT_PER_CHILD_LINE_18
    assert kinds.kind(LINE_18) is sk_catalog.SK428_DEPENDENT_CHILDREN_AMOUNT_LINE_18
    assert isinstance(kinds.kind(INPUT), CountKind)
    for each in (INPUT, AMOUNT, LINE_18):
        assert non_negative(kinds.kind(each))
    assert isinstance(kinds.kind(LINE_18), AmountKind)


def test_a_fraction_of_a_child_is_refused_and_a_whole_number_is_read() -> None:
    kind = saskatchewan_kinds().kind(INPUT)

    assert read_artifact(kind, "2").value == 2
    with pytest.raises(InvalidTextError, match="whole number"):
        read_artifact(kind, "1.5")
