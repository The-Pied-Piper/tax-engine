"""AB428 (2025) line 42, amounts transferred from your spouse or common-law partner.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 42 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule AB(S2))". Schedule AB(S2) line 11 is that figure
("Enter this amount on line 58640 of your Form AB428"), and another form reads an export only as a
record list, so the one step is core/record_total over the S2 export, as line 2 of Worksheet AB428
is over line 41. S2 always produces a figure (its inputs read 0), so the step has no blank rule.
The value, and line 43 adding it, are pinned end to end in
`end_to_end/test_return_alberta_schedule_ab_s2.py`.
"""

from __future__ import annotations

from pathlib import Path

import yaml

import tax_engine.jurisdictions.ca_ab
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ab.support import alberta_kinds
from tests.kinds import non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_ab.__file__).parent
    / "manifests/2025/ab428_credits_line_42.yaml"
)
IDENTIFIER = "ca-ab/ab428_amounts_transferred_line_42"


def test_the_part_has_one_record_total_step_over_the_schedule_ab_s2_export() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-ab/ab428_credits"}
    (step,) = part["capabilities"]
    assert {key: value for key, value in step.items() if key != "title"} == {
        "name": "core/record_total",
        "reference": "42",
        "unit": "ca/cad",
        "consumes": {"records": "ca-ab/schedule_ab_s2.schedule_ab_s2_amounts_transferred_line_11"},
        "produces": {"output": IDENTIFIER},
    }


def test_line_42_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = alberta_kinds().kind(IDENTIFIER)

    assert isinstance(kind, AmountKind)
    assert kind.value_type.__name__ == "Decimal"
    assert non_negative(kind)
