"""ON428 (2025) line 53, tax minus credits, computed from the real part file through the engine.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 53: Line 51 minus line 52 (if negative, enter
"0") =". Line 51 is a copy of line 8, on the first part of the form (`ca-on/on428`), so the part
is a `core/record_total` step over that part's line 8 export (line 51) and then line 51 minus line
50, not below zero (line 52 is a copy of line 50, read directly). Line 8 comes from the first
part, which this test declares with line 8 as its input and export; line 50
(`ca-on/on428_non_refundable_credits_line_50`) is an input of the test's second part, which
loads the take-home folder's
`on428_line_53.yaml` beside it. The output is `ca-on/on428_tax_minus_credits_line_53`,
exported by the form.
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
LINE_8 = "ca-on/on428_tax_on_taxable_income_line_8"
LINE_50 = "ca-on/on428_non_refundable_credits_line_50"
LINE_53 = "ca-on/on428_tax_minus_credits_line_53"
PART = "on428_line_53.yaml"

HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""

# Line 8 is on the first part of the form, so the test declares a first part of its own that gets
# line 8 as an input and exports it; line 50 stays an input of the second part.
FIRST_PART = f"""\
form:
  name: ca-on/on428
  required: true
  exports:
    - {LINE_8}
inputs:
  - name: {LINE_8}
    required: true
capabilities: []
"""

FORM = f"""\
form:
  name: ca-on/on428_tax
  required: true
  exports:
    - {LINE_53}
inputs:
  - name: {LINE_50}
    required: true
capabilities: []
"""


def _line_53(take_home_service: TakeHomeService, line_8: str, line_50: str) -> Decimal:
    kinds = bundled_kinds()
    worksheet = take_home_service(HEADER, FORM, PART, other_forms=(FIRST_PART,)).compute(
        TaxCalculationRequest(
            CODE,
            2025,
            (Artifact(kinds.kind(LINE_8), D(line_8)), Artifact(kinds.kind(LINE_50), D(line_50))),
        ),
    )["ca-on/on428_tax"][0]
    value = worksheet.get(kinds.kind(LINE_53)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("line_8", "line_50", "line_53"),
    [
        # A $70,000 salary: line 8 is 4,175.82 and line 50 is 864.37, so line 53 is 3,311.45.
        ("4175.82", "864.37", "3311.45"),
        # Credits larger than tax: 100.00 minus 150.00 is negative, so the line enters 0.
        ("100.00", "150.00", "0.00"),
        # Credits equal to tax: 500.00 minus 500.00 is 0.
        ("500.00", "500.00", "0.00"),
    ],
)
def test_line_53_is_line_8_minus_line_50_not_below_zero(
    take_home_service: TakeHomeService, line_8: str, line_50: str, line_53: str
) -> None:
    assert _line_53(take_home_service, line_8, line_50) == D(line_53)


def test_the_part_copies_line_8_from_the_first_part_as_line_51_then_subtracts_line_50() -> None:
    steps = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))["capabilities"]

    assert [(s["name"], s.get("reference"), s["consumes"]) for s in steps] == [
        (
            "core/record_total",
            "51",
            {"records": "ca-on/on428.on428_tax_on_taxable_income_line_8"},
        ),
        (
            "core/subtract_not_below_zero",
            "53",
            {
                "amount": "ca-on/on428_tax_from_line_8_line_51",
                "less": "ca-on/on428_non_refundable_credits_line_50",
            },
        ),
    ]
