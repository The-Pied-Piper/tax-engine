"""ON428-A (2025) Part B line 36.

Form text (Schedule ON428-A, CRA 5006-A-25E):
Line 36: Family income threshold, printed "65,0000.00" (a misprint for 65,000.00), a dataset
figure claimed whole.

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
    LIFT_FAMILY_INCOME_THRESHOLD_LINE_36,
)
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PART = "on428_a_line_36.yaml"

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
        - ca-on/lift_family_income_threshold_line_36
    """)


def _given(kind: AmountKind, amount: str | None) -> tuple[Artifact[Decimal], ...]:
    return () if amount is None else (Artifact(kind, D(amount)),)


def line_36(take_home_service: TakeHomeService) -> Decimal:
    worksheets = take_home_service(HEADER, FORM, PART).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (),
        ),
    )
    (sheet,) = worksheets["ca-on/on428_a"]
    return sheet.get(LIFT_FAMILY_INCOME_THRESHOLD_LINE_36).value


@pytest.mark.parametrize(
    "expected",
    [
        "65000.00",
    ],
)
def test_line_36_is_the_printed_figure(take_home_service: TakeHomeService, expected: str) -> None:
    assert line_36(take_home_service) == D(expected)
