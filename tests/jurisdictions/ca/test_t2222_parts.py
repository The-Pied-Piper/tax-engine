"""The part files of the federal form `ca/t2222` (Form T2222, Northern Residents Deductions, 2025):
one part per printed line, a header part with the exports and an inputs part.

Zone A only: lines 1 to 5, line 11 (which is line 5, as Zone B is not built), 12, 13, 16 and the
Step 4 lines 17 to 19. Lines 11, 17 and 18 print another line unchanged, so they have no part: line
13 reads line 5, and line 19 reads lines 13 and 16 ("Line 17 plus line 18"). Titles are the
printed ones and are not pinned here; the values are tested through the engine in
`test_t2222_lines.py`.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tests.federal_forms import FEDERAL_FORMS

FOLDER = FEDERAL_FORMS / "t2222"
PARTS = {
    "t2222.yaml",
    "t2222_inputs.yaml",
    "t2222_line_1.yaml",
    "t2222_line_2.yaml",
    "t2222_line_3.yaml",
    "t2222_line_5.yaml",
    "t2222_line_12.yaml",
    "t2222_line_13.yaml",
    "t2222_line_16.yaml",
    "t2222_line_19.yaml",
}
CAD = "ca/cad"


def load(name: str) -> dict[str, Any]:
    loaded: dict[str, Any] = yaml.safe_load((FOLDER / name).read_text(encoding="utf-8"))
    return loaded


def steps(name: str) -> list[dict[str, Any]]:
    """The part's steps without their titles."""
    part = load(name)
    assert part["form"] == {"name": "ca/t2222"}
    return [
        {key: value for key, value in step.items() if key != "title"}
        for step in part["capabilities"]
    ]


def test_the_form_has_a_part_per_printed_line_and_no_more() -> None:
    assert {path.name for path in FOLDER.glob("*.yaml")} == PARTS


def test_the_header_names_the_form_and_exports_line_19() -> None:
    part = load("t2222.yaml")

    assert part["form"]["name"] == "ca/t2222"
    assert part["form"]["required"] is True
    assert part["form"]["exports"] == ["ca/t2222_line_19"]
    assert part["capabilities"] == []


@pytest.mark.parametrize(
    ("name", "reference", "default"),
    [
        ("ca/t2222_line_1_days", "1", 0),
        ("ca/t2222_line_2_days", "2", 0),
        ("ca/t2222_line_4", "4", None),
        ("ca/t2222_line_14", "14", None),
        ("ca/t2222_line_15", "15", None),
    ],
)
def test_the_inputs_are_optional_and_left_blank_or_zero(
    name: str, reference: str, default: object
) -> None:
    part = load("t2222_inputs.yaml")
    (declared,) = [each for each in part["inputs"] if each["name"] == name]

    assert part["form"] == {"name": "ca/t2222"}
    assert declared["required"] is False
    assert declared["reference"] == reference
    assert declared["default"] in (default, str(default))


def test_the_inputs_part_declares_the_five_inputs_and_no_other() -> None:
    part = load("t2222_inputs.yaml")

    assert [each["name"] for each in part["inputs"]] == [
        "ca/t2222_line_1_days",
        "ca/t2222_line_2_days",
        "ca/t2222_line_4",
        "ca/t2222_line_14",
        "ca/t2222_line_15",
    ]


@pytest.mark.parametrize(
    ("part", "days", "output"),
    [
        ("t2222_line_1.yaml", "ca/t2222_line_1_days", "ca/t2222_line_1"),
        ("t2222_line_2.yaml", "ca/t2222_line_2_days", "ca/t2222_line_2"),
    ],
)
def test_lines_1_and_2_are_the_days_times_the_amount_per_day(
    part: str, days: str, output: str
) -> None:
    reference = output.rsplit("_", 1)[1]

    assert steps(part) == [
        {
            "name": "core/per_unit_amount",
            "reference": reference,
            "unit": CAD,
            "params": {"amount": "ca/northern_residency_amount_per_day"},
            "consumes": {"count": days},
            "produces": {"output": output},
        }
    ]


def test_line_3_adds_lines_1_and_2() -> None:
    assert steps("t2222_line_3.yaml") == [
        {
            "name": "core/sum",
            "reference": "3",
            "unit": CAD,
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_1", "ca/t2222_line_2"]},
            "produces": {"output": "ca/t2222_line_3"},
        }
    ]


def test_line_5_is_line_3_less_line_4_read_as_0_when_blank_and_not_below_zero() -> None:
    assert steps("t2222_line_5.yaml") == [
        {
            "name": "core/subtract_not_below_zero",
            "reference": "5",
            "unit": CAD,
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"amount": "ca/t2222_line_3", "less": "ca/t2222_line_4"},
            "blank": {"less": "0"},
            "produces": {"output": "ca/t2222_line_5"},
        }
    ]


def test_line_12_copies_the_t1_net_income_then_takes_20_percent() -> None:
    copy, rate = steps("t2222_line_12.yaml")

    assert copy == {
        "name": "core/record_total",
        "unit": CAD,
        "consumes": {"records": "ca/t1_taxable_income.net_income"},
        "produces": {"output": "ca/t2222_net_income_line_23600"},
    }
    assert rate == {
        "name": "core/apply_rate",
        "reference": "12",
        "unit": CAD,
        "params": {"rate": "ca/northern_residency_rate"},
        "consumes": {"base": "ca/t2222_net_income_line_23600"},
        "produces": {"output": "ca/t2222_line_12"},
    }


def test_line_13_is_the_lesser_of_line_5_read_as_line_11_and_line_12() -> None:
    assert steps("t2222_line_13.yaml") == [
        {
            "name": "core/lesser_of",
            "reference": "13",
            "unit": CAD,
            "consumes": {"amounts": ["ca/t2222_line_5", "ca/t2222_line_12"]},
            "produces": {"output": "ca/t2222_line_13"},
        }
    ]


def test_line_16_adds_the_optional_lines_14_and_15_read_as_0_when_blank() -> None:
    assert steps("t2222_line_16.yaml") == [
        {
            "name": "core/sum",
            "reference": "16",
            "unit": CAD,
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_14", "ca/t2222_line_15"]},
            "blank": {"ca/t2222_line_14": "0", "ca/t2222_line_15": "0"},
            "produces": {"output": "ca/t2222_line_16"},
        }
    ]


def test_line_19_adds_line_13_as_line_17_and_line_16_as_line_18() -> None:
    assert steps("t2222_line_19.yaml") == [
        {
            "name": "core/sum",
            "reference": "19",
            "unit": CAD,
            "params": {"rounding": "ca/cent_rounding"},
            "consumes": {"parts": ["ca/t2222_line_13", "ca/t2222_line_16"]},
            "produces": {"output": "ca/t2222_line_19"},
        }
    ]
