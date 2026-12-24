"""ON428-A (2025) Part B line 41.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 41: Line 29 minus line 40 (if negative, enter "0"). Line 29 is a copy of line 5 (capped at
875).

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
    LIFT_CREDIT_FAMILY,
    LIFT_FAMILY_REDUCTION_LINE_40,
    LIFT_MAXIMUM_CREDIT,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_41.yaml"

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
        - ca-on/lift_credit_family
    inputs:
      - name: ca-on/lift_maximum_credit
        required: true
      - name: ca-on/lift_family_reduction_line_40
        required: true
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_41(take_home_service: TakeHomeService, in_0: str | None, in_1: str | None) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (
                *_given(LIFT_MAXIMUM_CREDIT, in_0),
                *_given(LIFT_FAMILY_REDUCTION_LINE_40, in_1),
            ),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_CREDIT_FAMILY).value


@pytest.mark.parametrize(
    ("in_0", "in_1", "expected"),
    [
        ("875.00", "236.75", "638.25"),
        ("875.00", "1236.75", "0.00"),
    ],
)
def test_line_41_is_the_printed_figure(
    take_home_service: TakeHomeService, in_0: str | None, in_1: str | None, expected: str
) -> None:
    assert line_41(take_home_service, in_0, in_1) == D(expected)
