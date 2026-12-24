"""ON428-A (2025) Part B line 27.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 27: Line 25 plus line 26. One core/sum over the two partner inputs; each left out is read
as 0.

The manifest part is loaded from the package; the
header and the form's export are made up here, because the shared scaffold owns them. The upstream
figures are plain starting inputs here.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_on.catalog import (
    LIFT_SPOUSE_RDSP_INCOME_LINE_26,
    LIFT_SPOUSE_UCCB_INCOME_LINE_25,
    LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_27.yaml"

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    """)
FORM = dedent("""\
    form:
      name: ca-on/on428_a
      required: true
      exports:
        - ca-on/lift_spouse_uccb_rdsp_income_line_27
    inputs:
      - name: ca-on/lift_spouse_uccb_income_line_25
        required: false
        default: null
        basis: a figure of the partner's return
      - name: ca-on/lift_spouse_rdsp_income_line_26
        required: false
        default: null
        basis: a figure of the partner's return
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_27(take_home_service: TakeHomeService, in_0: str | None, in_1: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_SPOUSE_UCCB_INCOME_LINE_25, in_0),
                *_given(LIFT_SPOUSE_RDSP_INCOME_LINE_26, in_1),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "expected"),
    [
        ("25000", "1000", "26000.00"),
        ("300", None, "300.00"),
        (None, None, "0.00"),
    ],
)
def test_line_27_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, expected: str
) -> None:
    assert line_27(take_home_service, in_0, in_1) == D(expected)
