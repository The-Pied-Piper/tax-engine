"""ON428 (2025) line 34, the amounts transferred from a spouse or common-law partner.

Form text (Form ON428, CRA 5006-c-25e.txt): "Line 34 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule ON(S2))". Schedule ON(S2) line 11 says to enter its
result on line 58640 of Form ON428. Another form's export is read only as a record list, so the one
step is core/record_total over `ca-on/on428_s2.on428_s2_amounts_transferred_line_11`. This test
declares an S2 form of its own whose line 11 is an input and an export. Line 35 adding the result is
pinned by the line 35 module; the real S2 form by the end-to-end test.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_on.catalog import (
    ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34,
    ON428_S2_AMOUNTS_TRANSFERRED_LINE_11,
)
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService
from tests.kinds import bundled_kinds, non_negative

D = Decimal
PART = "on428_line_34.yaml"
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
S2 = dedent("""\
    form:
      name: ca-on/on428_s2
      required: true
      exports:
        - ca-on/on428_s2_amounts_transferred_line_11
    inputs:
      - name: ca-on/on428_s2_amounts_transferred_line_11
        required: true
    """)
FORM = dedent("""\
    form:
      name: ca-on/on428_tax
      required: true
      exports:
        - ca-on/on428_amounts_transferred_from_spouse_line_34
    """)


def test_line_34_is_the_total_of_the_s2_line_11_export(
    take_home_service: TakeHomeService,
) -> None:
    worksheets = take_home_service(HEADER, FORM, PART, other_forms=(S2,)).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"),
            2025,
            (Artifact(ON428_S2_AMOUNTS_TRANSFERRED_LINE_11, D("3501.25")),),
        )
    )
    (sheet,) = worksheets["ca-on/on428_tax"]

    assert sheet.get(ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34).value == D("3501.25")


def test_the_part_is_one_record_total_of_the_s2_export_titled_and_referenced() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on428_tax"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amounts transferred from your spouse or common-law partner",
            "reference": "34",
            "unit": "ca/cad",
            "consumes": {"records": "ca-on/on428_s2.on428_s2_amounts_transferred_line_11"},
            "produces": {"output": "ca-on/on428_amounts_transferred_from_spouse_line_34"},
        }
    ]


def test_the_line_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = bundled_kinds().kind(ON428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_34.identifier)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
