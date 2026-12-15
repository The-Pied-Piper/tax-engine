"""Schedule MB428-A (2025) lines 7, 8 and 9, the amounts for each disability claim, disabled
dependant and dependent child.

Form text (CRA 5007-a-25e.txt): "Line 7: Number of disability claims Line 60720 multiplied by
$2,752 =", "Line 8: Number of disabled dependants Line 60740 multiplied by $2,752 =" and "Line 9:
Number of dependent children Line 60760 multiplied by $2,752 =". The schedule asks the same counts
as MB479 lines 14, 15 and 16, so (the ticket's build plan) it reads those inputs and asks nothing
new. Built as line 4 is: the count read from the MB479 form's export, the printed claim, and their
product, which is the line. See the line 10 test for the sum and the end-to-end test for the whole
return.

The real part is composed beside a stand-in for the MB479 form that exports the three counts, and
the real inputs of those counts. The figures are hand-computed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_mb.mb428_a_support import MB479_COUNTS_STUB
from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line

# Line, the MB479 count it reads (the MB479 line number and the name of its kind), the name the
# line's kinds carry and the title the printed line gives its count.
LINES = {
    "7": ("14", "disability_claims_number", "disability", "Number of disability claims"),
    "8": (
        "15",
        "disabled_dependants_number",
        "disabled_dependants",
        "Number of disabled dependants",
    ),
    "9": ("16", "dependent_children_number", "dependent_children", "Number of dependent children"),
}
COUNT_PARTS = tuple(MB_PARTS / f"mb479_line_{n}_inputs.yaml" for n in ("14", "15", "16"))


def _expected_part(line: str) -> dict[str, Any]:
    mb479_line, count, name, title = LINES[line]
    number = f"ca-mb/mb428_a_{count}_line_{line}"
    claim = f"ca-mb/mb428_a_{name}_amount_claim_line_{line}"
    return {
        "form": {"name": "ca-mb/mb428_a"},
        "capabilities": [
            {
                "name": "core/first_record_count",
                "title": f"{title} number",
                "consumes": {"records": f"ca-mb/mb479.mb479_{count}_line_{mb479_line}"},
                "produces": {"output": number},
            },
            {
                "name": "core/credit_amount",
                "title": f"{title} claim",
                "unit": "ca/cad",
                "params": {"amount": f"ca-mb/family_tax_benefit_{name}_amount_line_{line}"},
                "produces": {"output": claim},
            },
            {
                "name": "core/times_count",
                "title": title,
                "reference": line,
                "unit": "ca/cad",
                "params": {"rounding": "ca-mb/cent_rounding"},
                "consumes": {"amount": claim, "count": number},
                "produces": {"output": f"ca-mb/mb428_a_{name}_amount_line_{line}"},
            },
        ],
    }


@pytest.mark.parametrize("line", LINES)
def test_the_part_is_the_count_the_claim_and_the_product(line: str) -> None:
    part = yaml.safe_load((MB_PARTS / f"mb428_a_line_{line}.yaml").read_text(encoding="utf-8"))

    assert part == _expected_part(line)


@pytest.mark.parametrize(
    ("line", "count", "expected"),
    [
        ("7", "1", "2752.00"),
        ("8", "2", "5504.00"),
        ("9", "3", "8256.00"),
        ("9", None, "0.00"),
    ],
)
def test_the_line_is_the_printed_claim_times_the_mb479_count(
    tmp_path: Path, line: str, count: str | None, expected: str
) -> None:
    mb479_line, kind, name, _ = LINES[line]

    value = compute_line(
        tmp_path,
        f"mb428_a_line_{line}.yaml",
        {},
        f"ca-mb/mb428_a_{name}_amount_line_{line}",
        extra_parts=(MB479_COUNTS_STUB, *COUNT_PARTS),
        part_inputs={} if count is None else {f"ca-mb/mb479_{kind}_line_{mb479_line}": count},
        form_name="ca-mb/mb428_a",
    )

    assert str(value) == expected
