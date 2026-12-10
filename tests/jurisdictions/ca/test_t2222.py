"""The header part of the federal form `ca/t2222` (Form T2222, Northern Residents Deductions, 2025):
its name, title, exports and the part files it is made of.

Lines 4, 9, 14, 17 and 18 have no line part: 4, 9 and 14 are inputs, 17 and 18 print another
line unchanged. Each line part has its own test module.
"""

from __future__ import annotations

from tests.federal_forms import FEDERAL_FORMS
from tests.t2222_support import load_part

PARTS = {
    "t2222.yaml",
    "t2222_inputs.yaml",
    "t2222_line_1.yaml",
    "t2222_line_2.yaml",
    "t2222_line_3.yaml",
    "t2222_line_5.yaml",
    "t2222_line_6.yaml",
    "t2222_line_7.yaml",
    "t2222_line_8.yaml",
    "t2222_line_10.yaml",
    "t2222_line_11.yaml",
    "t2222_line_12.yaml",
    "t2222_line_13.yaml",
    "t2222_line_15.yaml",
    "t2222_line_16.yaml",
    "t2222_line_19.yaml",
}


def test_the_form_has_a_part_per_computed_line_and_no_more() -> None:
    assert {path.name for path in (FEDERAL_FORMS / "t2222").glob("*.yaml")} == PARTS


def test_the_header_names_the_form_and_exports_lines_19_11_and_12() -> None:
    part = load_part("t2222.yaml")

    assert part["form"]["name"] == "ca/t2222"
    assert part["form"]["title"] == "Form T2222: Northern Residents Deductions"
    assert part["form"]["required"] is True
    assert part["form"]["exports"] == [
        "ca/t2222_line_19",
        "ca/t2222_line_11",
        "ca/t2222_line_12",
    ]
    assert part["capabilities"] == []
