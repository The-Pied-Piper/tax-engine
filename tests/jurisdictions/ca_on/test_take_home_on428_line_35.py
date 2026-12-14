"""ON428 (2025) line 35, computed from the real part file through the real engine.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 35: Add lines 31 to 34." Line 35 is one
core/sum over line 31 and line 32, the student loan interest
(`ca-on/on428_student_loan_interest_line_32`). Line 31 is on the first part of the form
(`ca-on/on428`), so a `core/record_total` step reads that part's line 31 export first. Lines 33 and
34 are not built. This test declares a first part with line 31 as its input and export, line 32 as
an input of the second part, and loads the take-home folder's `on428_line_35.yaml` beside it.
The output is `ca-on/on428_credits_with_transfers_line_35`, exported by the form.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService
from tests.kinds import bundled_kinds

D = Decimal
CODE = JurisdictionCode("CA-ON")
LINE_31 = "ca-on/on428_credits_with_disability_line_31"
LINE_32 = "ca-on/on428_student_loan_interest_line_32"
LINE_35 = "ca-on/on428_credits_with_transfers_line_35"
PART = "on428_line_35.yaml"

HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""

# Line 31 is on the first part of the form, so the test declares a first part of its own that gets
# line 31 as an input and exports it; line 32 stays an input of the second part.
FIRST_PART = f"""\
form:
  name: ca-on/on428
  required: true
  exports:
    - {LINE_31}
inputs:
  - name: {LINE_31}
    required: true
capabilities: []
"""

FORM = f"""\
form:
  name: ca-on/on428_tax
  required: true
  exports:
    - {LINE_35}
inputs:
  - name: {LINE_32}
    required: true
capabilities: []
"""


def _line_35(take_home_service: TakeHomeService, line_31: str, line_32: str) -> Decimal:
    kinds = bundled_kinds()
    worksheet = take_home_service(HEADER, FORM, PART, other_forms=(FIRST_PART,)).compute(
        TaxCalculationRequest(
            CODE,
            2025,
            (Artifact(kinds.kind(LINE_31), D(line_31)), Artifact(kinds.kind(LINE_32), D(line_32))),
        ),
    )["ca-on/on428_tax"][0]
    value = worksheet.get(kinds.kind(LINE_35)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("line_31", "line_32", "line_35"),
    [
        # A $20,000 salary: line 31 is 13,891.75 and line 32 is 0, so line 35 is 13,891.75.
        ("13891.75", "0", "13891.75"),
        # 500.00 of student loan interest is added to line 31.
        ("13891.75", "500.00", "14391.75"),
    ],
)
def test_line_35_adds_lines_31_and_32(
    take_home_service: TakeHomeService, line_31: str, line_32: str, line_35: str
) -> None:
    assert _line_35(take_home_service, line_31, line_32) == D(line_35)


def test_the_part_reads_line_31_from_the_first_part_then_sums() -> None:
    steps = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))["capabilities"]

    assert [(s["name"], s["consumes"]) for s in steps] == [
        ("core/record_total", {"records": "ca-on/on428.on428_credits_with_disability_line_31"}),
        (
            "core/sum",
            {"parts": ["ca-on/on428_credits_from_line_31_line_35", LINE_32]},
        ),
    ]
