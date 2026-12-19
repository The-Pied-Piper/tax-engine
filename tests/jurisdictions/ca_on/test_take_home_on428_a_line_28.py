"""ON428-A (2025) Part B line 28.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 28: Line 24 minus line 27 (if negative, enter "0") Your spouse's or common-law partner's
adjusted net income.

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
    LIFT_SPOUSE_ADJUSTED_NET_INCOME_LINE_28,
    LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24,
    LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_28.yaml"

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
        - ca-on/lift_spouse_adjusted_net_income_line_28
    inputs:
      - name: ca-on/lift_spouse_income_and_repayments_line_24
        required: true
      - name: ca-on/lift_spouse_uccb_rdsp_income_line_27
        required: true
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_28(take_home_service: TakeHomeService, in_0: str | None, in_1: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24, in_0),
                *_given(LIFT_SPOUSE_UCCB_RDSP_INCOME_LINE_27, in_1),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_SPOUSE_ADJUSTED_NET_INCOME_LINE_28).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "expected"),
    [
        ("66000.00", "26000.00", "40000.00"),
        ("100.00", "500.00", "0.00"),
        ("-400.00", "0.00", "0.00"),
    ],
)
def test_line_28_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, expected: str
) -> None:
    assert line_28(take_home_service, in_0, in_1) == D(expected)
