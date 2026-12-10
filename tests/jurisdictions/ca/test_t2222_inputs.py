"""The inputs part of the federal form `ca/t2222`: the inputs a salary-only caller does not give.

Line 1 and line 2 days (read as 365 when left out), line 4 (special work site benefits), line 6 and
line 7 days (Zone B, read as 0) and line 9 (special work site benefits), line 14
(Amount A of Chart B) and the box B total that line 15 takes 50% of. All are optional. The wording
(titles and bases) carries the form's conditions and is not pinned here; the reference and the
optional default are.
"""

from __future__ import annotations

from typing import Any

import pytest

from tests.t2222_support import load_part

NAMES = [
    "ca/t2222_line_1_days",
    "ca/t2222_line_2_days",
    "ca/t2222_line_4",
    "ca/t2222_line_6_days",
    "ca/t2222_line_7_days",
    "ca/t2222_line_9",
    "ca/t2222_line_14",
    "ca/t2222_box_b_total",
]


def inputs() -> list[dict[str, Any]]:
    part = load_part("t2222_inputs.yaml")
    assert part["form"] == {"name": "ca/t2222"}
    declared: list[dict[str, Any]] = part["inputs"]
    return declared


def test_the_part_declares_the_eight_inputs_and_no_other() -> None:
    assert [each["name"] for each in inputs()] == NAMES


@pytest.mark.parametrize(
    ("name", "reference", "default"),
    [
        ("ca/t2222_line_1_days", "1", 365),
        ("ca/t2222_line_2_days", "2", 365),
        ("ca/t2222_line_4", "4", None),
        ("ca/t2222_line_6_days", "6", 0),
        ("ca/t2222_line_7_days", "7", 0),
        ("ca/t2222_line_9", "9", None),
        ("ca/t2222_line_14", "14", None),
        ("ca/t2222_box_b_total", None, None),
    ],
)
def test_each_input_is_optional_and_left_blank_or_zero(
    name: str, reference: str | None, default: object
) -> None:
    (declared,) = [each for each in inputs() if each["name"] == name]

    assert declared["required"] is False
    assert declared["default"] in (default, str(default))
    if reference is not None:
        assert declared["reference"] == reference
