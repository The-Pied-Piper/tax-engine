"""ON428 (2025) line 33, the unused tuition and education amounts, as the part file builds it.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 33 and line 58560: Your unused tuition and
education amounts (attach Schedule ON(S11))". Schedule ON(S11) line 5 says to enter its amount on
line 58560, so the part is one core/record_total over that schedule's line 5 export. The line's
value, and line 35 adding it, are pinned by the line 35 test and the S11 end-to-end test.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_on
from tax_engine.domain.kinds import AmountKind
from tests.kinds import bundled_kinds, non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_on.__file__).parent
    / "manifests"
    / "2025"
    / "on428_line_33.yaml"
)
KIND = "ca-on/on428_unused_tuition_line_33"
STEP: dict[str, Any] = {
    "name": "core/record_total",
    "reference": "33",
    "unit": "ca/cad",
    "consumes": {"records": "ca-on/on_s11.on_s11_amount_claimed_line_5"},
    "produces": {"output": KIND},
}


def test_the_part_is_one_record_total_of_the_schedule_line_5_export() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on428_tax"}
    (step,) = part["capabilities"]
    # The title is wording; every other key is pinned.
    assert {key: value for key, value in step.items() if key != "title"} == STEP


def test_the_line_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = bundled_kinds().kind(KIND)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
