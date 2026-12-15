"""ON428 (2025) line 75, the dependent children reduction (box B).

Form text (Form ON428, CRA 5006-C): "Reduction for dependent children born in 2007 or later: Line
75 and line 60969: Number of dependent children multiplied by $544 =".

Box A is the optional count, the printed $544 is the amount step, and core/times_count gives box
B. Hand figures: 1 child is 544.00, 2 children 1,088.00, none 0.00. The count and amount parts are
loaded beside the step, as the real manifest holds them.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService
from tests.kinds import bundled_kinds

D = Decimal
LINE_75_INPUT = "ca-on/on428_dependent_children_number_line_75"
LINE_75_AMOUNT = "ca-on/dependent_children_amount_line_75"
LINE_75 = "ca-on/on428_dependent_children_reduction_line_75"
PARTS = ("on428_line_75_input.yaml", "on428_line_75_amount.yaml", "on428_line_75.yaml")

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent(f"""\
    form:
      name: ca-on/on428_tax
      required: true
      exports:
        - {LINE_75}
    """)


@pytest.mark.parametrize(("count", "line_75"), [(None, "0.00"), (1, "544.00"), (2, "1088.00")])
def test_line_75_is_the_count_times_544(
    take_home_service: TakeHomeService, count: int | None, line_75: str
) -> None:
    kinds = bundled_kinds()
    given = () if count is None else (Artifact(kinds.kind(LINE_75_INPUT), count),)
    worksheet = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, given)
    )["ca-on/on428_tax"][0]

    assert worksheet.get(kinds.kind(LINE_75)).value == D(line_75)


def test_the_part_is_one_times_count_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_line_75.yaml").read_text(encoding="utf-8"))

    assert part["capabilities"] == [
        {
            "name": "core/times_count",
            "reference": "75 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-on/cent_rounding"},
            "consumes": {"amount": LINE_75_AMOUNT, "count": LINE_75_INPUT},
            "produces": {"output": LINE_75},
        }
    ]
