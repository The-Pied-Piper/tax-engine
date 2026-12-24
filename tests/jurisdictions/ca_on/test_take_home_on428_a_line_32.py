"""ON428-A (2025) Part B line 32.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 32: Line 30 minus line 31 (if negative, enter "0"). Line 30 is a copy of line 13.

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
    LIFT_ADJUSTED_NET_INCOME,
    LIFT_FAMILY_EXCESS_OVER_INDIVIDUAL_THRESHOLD_LINE_32,
    LIFT_FAMILY_INDIVIDUAL_INCOME_THRESHOLD_LINE_31,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_32.yaml"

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
        - ca-on/lift_family_excess_over_individual_threshold_line_32
    inputs:
      - name: ca-on/lift_adjusted_net_income
        required: true
      - name: ca-on/lift_family_individual_income_threshold_line_31
        required: true
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_32(take_home_service: TakeHomeService, in_0: str | None, in_1: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_ADJUSTED_NET_INCOME, in_0),
                *_given(LIFT_FAMILY_INDIVIDUAL_INCOME_THRESHOLD_LINE_31, in_1),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_FAMILY_EXCESS_OVER_INDIVIDUAL_THRESHOLD_LINE_32).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "expected"),
    [
        ("49535.00", "32500.00", "17035.00"),
        ("29735.00", "32500.00", "0.00"),
    ],
)
def test_line_32_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, expected: str
) -> None:
    assert line_32(take_home_service, in_0, in_1) == D(expected)
