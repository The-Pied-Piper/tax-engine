"""AB428 (2025) line 40, the student loan interest, as the part file builds it.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 40 and line 58520: Interest paid on your student
loans (amount from line 31900 of your return)". The amount is T1 line 31900, asked once on the
`ca/t1_lines_copied_by_provinces` form as `ca/student_loan_interest`; this part has no input of its
own and is one core/record_total over that form's export. Its value, and line 43 adding it, are
pinned by the line 43 test and by the taken-once test.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_ab
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_ab.support import alberta_kinds
from tests.kinds import non_negative

PART = (
    Path(tax_engine.jurisdictions.ca_ab.__file__).parent
    / "manifests"
    / "2025"
    / "ab428_credits_line_40.yaml"
)
KIND = "ca-ab/ab428_student_loan_interest_line_40"
STEP: dict[str, Any] = {
    "name": "core/record_total",
    "reference": "40",
    "unit": "ca/cad",
    "consumes": {"records": "ca/t1_lines_copied_by_provinces.student_loan_interest_line_31900"},
    "produces": {"output": KIND},
}


def test_the_part_is_one_record_total_of_the_t1_export() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-ab/ab428_credits"}
    (step,) = part["capabilities"]
    # The title is wording; every other key is pinned.
    assert {key: value for key, value in step.items() if key != "title"} == STEP


def test_the_line_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = alberta_kinds().kind(KIND)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
