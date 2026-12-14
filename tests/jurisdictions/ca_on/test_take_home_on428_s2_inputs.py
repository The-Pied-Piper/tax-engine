"""Schedule ON(S2) (2025) inputs: every figure taken from the spouse's or common-law partner's own
Form ON428 or return.

Form text (CRA 5006-s2-25e.txt, Schedule ON(S2)): "Enter the amount from line 58080 of their Form
ON428" (line 1), "line 58360" (line 2), "line 58440" (line 3), "Enter the amount from line 26000 of
their return" and "Amount from line 8 of their Form ON428" (line 5), "line 58040" (line 6), "line
24" (line 7), "line 58560" (line 8) of their Form ON428. The engine does not compute their return,
so each is an input, optional and read as 0 when a request leaves it out for lines 1 to 3; the two
figures line 5 reads and lines 6 to 8 are read blank (line 5's and line 9's modules pin what they do
with a blank).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_on
from tax_engine.domain.kinds import AmountKind
from tests.kinds import bundled_kinds, non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_on.__file__).parent
    / "manifests"
    / "2025"
    / "on428_s2_inputs.yaml"
)
NAMES = [
    "ca-on/on428_s2_age_amount_line_1",
    "ca-on/on428_s2_pension_income_amount_line_2",
    "ca-on/on428_s2_disability_amount_line_3",
    "ca-on/on428_s2_spouse_taxable_income_line_5_input",
    "ca-on/on428_s2_spouse_tax_line_5_input",
    "ca-on/on428_s2_line_6_input",
    "ca-on/on428_s2_line_7_input",
    "ca-on/on428_s2_line_8_input",
]
BLANK_NAMES = {NAMES[3], NAMES[4], NAMES[5], NAMES[6], NAMES[7]}


def test_the_part_declares_eight_optional_cad_inputs_defaulting_in_line_order() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on428_s2"}
    assert [(i["name"], i["unit"], i["required"], i["default"]) for i in part["inputs"]] == [
        (name, "ca/cad", False, None if name in BLANK_NAMES else "0") for name in NAMES
    ]


@pytest.mark.parametrize("identifier", NAMES)
def test_each_input_is_a_registered_non_negative_amount_kind(identifier: str) -> None:
    kind = bundled_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
