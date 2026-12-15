"""ON428-A (2025) Part B line 38.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 38: Enter whichever is more: amount from line 32 or line 37.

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
    LIFT_FAMILY_EXCESS_OVER_FAMILY_THRESHOLD_LINE_37,
    LIFT_FAMILY_EXCESS_OVER_INDIVIDUAL_THRESHOLD_LINE_32,
    LIFT_FAMILY_LARGER_EXCESS_LINE_38,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_38.yaml"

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
        - ca-on/lift_family_larger_excess_line_38
    inputs:
      - name: ca-on/lift_family_excess_over_individual_threshold_line_32
        required: true
      - name: ca-on/lift_family_excess_over_family_threshold_line_37
        required: true
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_38(take_home_service: TakeHomeService, in_0: str | None, in_1: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_FAMILY_EXCESS_OVER_INDIVIDUAL_THRESHOLD_LINE_32, in_0),
                *_given(LIFT_FAMILY_EXCESS_OVER_FAMILY_THRESHOLD_LINE_37, in_1),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_FAMILY_LARGER_EXCESS_LINE_38).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "expected"),
    [
        ("17035.00", "14535.00", "17035.00"),
        ("2185.00", "9685.00", "9685.00"),
    ],
)
def test_line_38_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, expected: str
) -> None:
    assert line_38(take_home_service, in_0, in_1) == D(expected)
