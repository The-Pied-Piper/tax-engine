"""MB428 (2025) line 43, as the T1 medical expenses export: the part has no input of its own.

Form text (Form MB428, CRA 5007-c; that file is not in the confirmed cra-docs set, so the quote is
the one the part already carried): "Line 43 and line 58689: Amount from line 33099 of your
return". The amount is T1 line 33099, asked once on the `ca/t1_lines_copied_by_provinces` form (as
`ca/medical_expenses`) and exported as `medical_expenses_line_33099`. Another form reads an export
only as a record list, so the part is one core/record_total step that gives the same kind the
typed input gave (`ca-mb/mb428_medical_expenses_line_43`), and the lines after it are unchanged. A
salary-only caller has no medical expenses, so the line is 0. The figures through the engine are
in `test_t1_lines_copied_by_provinces_taken_once.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb

PART = (
    Path(tax_engine.jurisdictions.ca_mb.__file__).parent
    / "manifests"
    / "2025"
    / "mb428_credits_line_43.yaml"
)


def test_the_part_is_one_record_total_of_the_t1_export_and_has_no_input_of_its_own() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-mb/mb428_credits_part_2"}
    (step,) = part["capabilities"]
    # The title and the reference are wording; every other key is pinned.
    assert {key: value for key, value in step.items() if key not in ("title", "reference")} == {
        "name": "core/record_total",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_lines_copied_by_provinces.medical_expenses_line_33099"},
        "produces": {"output": "ca-mb/mb428_medical_expenses_line_43"},
    }
