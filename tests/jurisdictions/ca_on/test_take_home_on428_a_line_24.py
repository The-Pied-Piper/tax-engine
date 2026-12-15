"""ON428-A (2025) Part B line 24.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 24: Add lines 21 to 23. One core/sum over line 21 (signed, the partner net income), line 22
and line 23 (the partner inputs); each left out is read as 0.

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
    LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24,
    LIFT_SPOUSE_NET_INCOME_LINE_21,
    LIFT_SPOUSE_RDSP_REPAYMENT_LINE_23,
    LIFT_SPOUSE_UCCB_REPAYMENT_LINE_22,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_24.yaml"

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
        - ca-on/lift_spouse_income_and_repayments_line_24
    inputs:
      - name: ca-on/lift_spouse_net_income_line_21
        required: false
        default: null
        basis: a figure of the partner's return
      - name: ca-on/lift_spouse_uccb_repayment_line_22
        required: false
        default: null
        basis: a figure of the partner's return
      - name: ca-on/lift_spouse_rdsp_repayment_line_23
        required: false
        default: null
        basis: a figure of the partner's return
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_24(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, in_2: str | None
) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_SPOUSE_NET_INCOME_LINE_21, in_0),
                *_given(LIFT_SPOUSE_UCCB_REPAYMENT_LINE_22, in_1),
                *_given(LIFT_SPOUSE_RDSP_REPAYMENT_LINE_23, in_2),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_SPOUSE_INCOME_AND_REPAYMENTS_LINE_24).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "in_2", "expected"),
    [
        ("60000", "5000", "1000", "66000.00"),
        ("-500", "100", None, "-400.00"),
        (None, None, None, "0.00"),
    ],
)
def test_line_24_is_the_printed_figure(
    take_home_service: TakeHomeService,
    in_0: str | None,
    in_1: str | None,
    in_2: str | None,
    expected: str,
) -> None:
    assert line_24(take_home_service, in_0, in_1, in_2) == D(expected)
