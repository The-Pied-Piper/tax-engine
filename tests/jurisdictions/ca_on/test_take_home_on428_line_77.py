"""ON428 (2025) line 77, the tax reduction, computed from the real part file through the engine.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 77: Add lines 74 to 76. =". Line 76 (the
reduction for dependants with an impairment) is left out, its own ticket. So line 77 is one
calculation: a sum of line 74 (`ca-on/on428_basic_reduction_line_74`, the $294.00 basic reduction
at every salary) and line 75 (`ca-on/on428_dependent_children_reduction_line_75`, $544.00 for each
dependent child, 0.00 with none), read through core/sum. Line 78 reads line 77 later.

The inputs are lines 74 and 75, produced by other parts, so this test declares them as inputs in a
header of its own and loads the take-home folder's `on428_line_77.yaml` beside it. The output is
`ca-on/on428_tax_reduction_line_77`, exported by the form.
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
LINE_74 = "ca-on/on428_basic_reduction_line_74"
LINE_75 = "ca-on/on428_dependent_children_reduction_line_75"
LINE_77 = "ca-on/on428_tax_reduction_line_77"
PART = "on428_line_77.yaml"

HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""

FORM = f"""\
form:
  name: ca-on/on428_tax
  required: true
  exports:
    - {LINE_77}
inputs:
  - name: {LINE_74}
    required: true
  - name: {LINE_75}
    required: true
capabilities: []
"""


def _line_77(take_home_service: TakeHomeService, line_74: str, line_75: str) -> Decimal:
    kinds = bundled_kinds()
    worksheet = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            CODE,
            2025,
            (Artifact(kinds.kind(LINE_74), D(line_74)), Artifact(kinds.kind(LINE_75), D(line_75))),
        ),
    )["ca-on/on428_tax"][0]
    value = worksheet.get(kinds.kind(LINE_77)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("line_74", "line_75", "line_77"),
    [
        # No dependent children: line 75 is 0.00, so line 77 is the 294.00 basic reduction alone.
        ("294.00", "0.00", "294.00"),
        # Two dependent children: 2 x 544.00 = 1,088.00 added to 294.00 is 1,382.00.
        ("294.00", "1088.00", "1382.00"),
    ],
)
def test_line_77_adds_line_75_to_line_74(
    take_home_service: TakeHomeService, line_74: str, line_75: str, line_77: str
) -> None:
    assert _line_77(take_home_service, line_74, line_75) == D(line_77)


def test_the_part_is_one_sum_of_lines_74_and_75() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))

    assert part["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "77",
            "unit": "ca/cad",
            "params": {"rounding": "ca-on/cent_rounding"},
            "consumes": {"parts": [LINE_74, LINE_75]},
            "produces": {"output": LINE_77},
        }
    ]
