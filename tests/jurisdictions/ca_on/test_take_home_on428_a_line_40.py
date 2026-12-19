"""ON428-A (2025) Part B line 40.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 40: Line 38 multiplied by the percentage from line 39 (Applicable rate 5%, the ca-
on/lift_family_rate dataset).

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
    LIFT_FAMILY_LARGER_EXCESS_LINE_38,
    LIFT_FAMILY_REDUCTION_LINE_40,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_40.yaml"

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
        - ca-on/lift_family_reduction_line_40
    inputs:
      - name: ca-on/lift_family_larger_excess_line_38
        required: true
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_40(take_home_service: TakeHomeService, in_0: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (*_given(LIFT_FAMILY_LARGER_EXCESS_LINE_38, in_0),),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_FAMILY_REDUCTION_LINE_40).value


@pytest.mark.parametrize(
    ("in_0", "expected"),
    [
        ("4735.00", "236.75"),
        ("0.00", "0.00"),
        ("0.10", "0.01"),
    ],
)
def test_line_40_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, expected: str
) -> None:
    assert line_40(take_home_service, in_0) == D(expected)
