"""Schedule MB428-A (2025) lines 2 and 3, the amounts claimed on MB428 lines 58120 and 58160.

Form text (CRA 5007-a-25e.txt): "Line 2: Amount for dependent spouse or common-law partner claimed
on line 58120 of your Form MB428 Claim $2,065" and "Line 3: Amount for an eligible dependant
claimed on line 58160 of your Form MB428 Claim $2,065". The form prints no test for "claimed";
guide 5007-pc (lines 58120 and 58160) allows the claim when that person's net income is less than
$9,134, which is MB428 line 13 (line 58120) or line 16 (line 58160) above 0.00; a blank line, with
no partner or dependant net income given, is not claimed. Built as
MB479 line 13 is: a copy of the MB428 line read across the forms (a blank is read as 0), the
conditions dataset, the printed claim, and their product, which is the line. The two lines differ
only in the line they read and the names they carry. See the line 10 test for the sum and the
end-to-end test for the whole return.

The real part is composed beside a stand-in for the first part of the MB428 credits form that gives
lines 13 and 16 as optional inputs (blank when left out). The figures are hand-computed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line
from tests.jurisdictions.ca_mb.support import MB428_LINES_13_AND_16_STUB

# Line, the MB428 line it reads, the name its kinds and datasets carry and the printed line number
# on MB428 of the line it reads.
LINES = {
    "2": ("mb428_spouse_amount_line_13", "spouse", "58120"),
    "3": ("mb428_eligible_dependant_amount_line_16", "eligible_dependant", "58160"),
}


def _expected_part(line: str) -> dict[str, Any]:
    source, name, code = LINES[line]
    label = {
        "2": "Amount for dependent spouse or common-law partner",
        "3": "Amount for an eligible dependant",
    }[line]
    printed = f"{label} claimed on line {code} of your Form MB428"
    copy = f"ca-mb/mb428_a_{name}_amount_line_{code}"
    can_claim = f"ca-mb/mb428_a_{name}_amount_can_claim"
    claim = f"ca-mb/mb428_a_{name}_amount_claim_line_{line}"
    return {
        "form": {"name": "ca-mb/mb428_a"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": printed,
                "unit": "ca/cad",
                "consumes": {"records": f"ca-mb/mb428_credits.{source}"},
                "blank": {"records": {f"ca-mb/{source}": "0"}},
                "produces": {"output": copy},
            },
            {
                "name": "ca/count_by_conditions",
                "title": {
                    "2": "Can claim the amount for a dependent spouse or common-law partner",
                    "3": "Can claim the amount for an eligible dependant",
                }[line],
                "params": {"conditions": f"ca-mb/family_tax_benefit_{name}_amount_conditions"},
                "consumes": {"counts": [], "amounts": [copy]},
                "blank": {"amounts": "0"},
                "produces": {"output": can_claim},
            },
            {
                "name": "core/credit_amount",
                "title": {
                    "2": "Spouse or common-law partner amount claim",
                    "3": "Eligible dependant amount claim",
                }[line],
                "unit": "ca/cad",
                "params": {"amount": f"ca-mb/family_tax_benefit_{name}_amount_line_{line}"},
                "produces": {"output": claim},
            },
            {
                "name": "core/times_count",
                "title": printed,
                "reference": line,
                "unit": "ca/cad",
                "params": {"rounding": "ca-mb/cent_rounding"},
                "consumes": {"amount": claim, "count": can_claim},
                "produces": {"output": f"ca-mb/mb428_a_{name}_amount_line_{line}"},
            },
        ],
    }


@pytest.mark.parametrize("line", LINES)
def test_the_part_is_the_copy_the_conditions_the_claim_and_the_product(line: str) -> None:
    part = yaml.safe_load((MB_PARTS / f"mb428_a_line_{line}.yaml").read_text(encoding="utf-8"))

    assert part == _expected_part(line)


@pytest.mark.parametrize(
    ("line", "amount", "expected"),
    [
        ("2", "5000.00", "2065.00"),
        ("2", "0.00", "0.00"),
        ("2", None, "0.00"),
        ("3", "0.01", "2065.00"),
        ("3", "0.00", "0.00"),
        ("3", None, "0.00"),
    ],
)
def test_the_line_is_the_printed_claim_when_the_mb428_line_is_above_zero(
    tmp_path: Path, line: str, amount: str | None, expected: str
) -> None:
    source, name, code = LINES[line]

    value = compute_line(
        tmp_path,
        f"mb428_a_line_{line}.yaml",
        {},
        f"ca-mb/mb428_a_{name}_amount_line_{line}",
        extra_parts=(MB428_LINES_13_AND_16_STUB,),
        part_inputs={} if amount is None else {f"ca-mb/{source}": amount},
        form_name="ca-mb/mb428_a",
    )

    assert str(value) == expected
