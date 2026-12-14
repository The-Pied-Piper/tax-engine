"""ON428 (2025) line 35, computed from the real part file through the real engine.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 35: Add lines 31 to 34." Line 35 is one
core/sum over line 31, line 32 (`ca-on/on428_student_loan_interest_line_32`), line 33
(`ca-on/on428_unused_tuition_line_33`) and line 34, the amounts transferred from a spouse
(`ca-on/on428_amounts_transferred_from_spouse_line_34`). Line 31 is on the first part of the form
(`ca-on/on428`), so a `core/record_total` step reads that part's line 31 export first. This test
declares a first part with line 31 as its input and export, lines 32 to 34 as inputs of the second
part, and loads the take-home folder's `on428_line_35.yaml` beside it.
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
LINE_33 = "ca-on/on428_unused_tuition_line_33"
LINE_34 = "ca-on/on428_amounts_transferred_from_spouse_line_34"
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
  - name: {LINE_33}
    required: true
  - name: {LINE_34}
    required: true
capabilities: []
"""


def _line_35(
    take_home_service: TakeHomeService, line_31: str, line_32: str, line_33: str, line_34: str
) -> Decimal:
    kinds = bundled_kinds()
    worksheet = take_home_service(HEADER, FORM, PART, other_forms=(FIRST_PART,)).compute(
        TaxCalculationRequest(
            CODE,
            2025,
            (
                Artifact(kinds.kind(LINE_31), D(line_31)),
                Artifact(kinds.kind(LINE_32), D(line_32)),
                Artifact(kinds.kind(LINE_33), D(line_33)),
                Artifact(kinds.kind(LINE_34), D(line_34)),
            ),
        ),
    )["ca-on/on428_tax"][0]
    value = worksheet.get(kinds.kind(LINE_35)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("line_31", "line_32", "line_33", "line_34", "line_35"),
    [
        # A $20,000 salary: line 31 is 13,891.75, lines 32 to 34 are 0.
        ("13891.75", "0", "0", "0", "13891.75"),
        # 500.00 of student loan interest is added to line 31.
        ("13891.75", "500.00", "0", "0", "14391.75"),
        # 1,200.00 of unused tuition is added too.
        ("13891.75", "500.00", "1200.00", "0", "15591.75"),
        # 3,501.25 transferred from a spouse is added to line 31.
        ("13891.75", "0", "0", "3501.25", "17393.00"),
    ],
)
def test_line_35_adds_lines_31_to_34(
    take_home_service: TakeHomeService,
    line_31: str,
    line_32: str,
    line_33: str,
    line_34: str,
    line_35: str,
) -> None:
    assert _line_35(take_home_service, line_31, line_32, line_33, line_34) == D(line_35)


def test_the_part_reads_line_31_from_the_first_part_then_sums() -> None:
    steps = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))["capabilities"]

    assert [(s["name"], s["consumes"]) for s in steps] == [
        ("core/record_total", {"records": "ca-on/on428.on428_credits_with_disability_line_31"}),
        (
            "core/sum",
            {
                "parts": [
                    "ca-on/on428_credits_from_line_31_line_35",
                    LINE_32,
                    LINE_33,
                    LINE_34,
                ]
            },
        ),
    ]
