"""Revenu Quebec TP-1 (2025) line 431, "Credits transferred from one spouse to the other", as the
Quebec take-home manifest wires it: one `core/greater_of` of the optional input (the negative amount
of the spouse's own line 430, when the caller knows it) and the amount worked out from the spouse's
line 275 (`test_take_home_tp1_spouse_credits.py`), so the input wins only above that lower bound.
The chain runs the real parts of the spouse's form and of the lines it reads."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import (
    TP1_CREDITS_TRANSFERRED_BETWEEN_SPOUSES_LINE_431,
    TP1_LINE_431,
)
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import HEADER
from tests.jurisdictions.ca_qc.tp1_tax_support import LINE_431_PARTS

D = Decimal
FORM = "ca-qc/tp1_tax"
IDENTIFIER = "ca-qc/tp1_line_431"
PART = "tp1_tax_line_431.yaml"
PARTS = LINE_431_PARTS


def _declaration() -> str:
    exports = f"  exports:\n    - {IDENTIFIER}\n"
    return f"form:\n  name: {FORM}\n  required: true\n{exports}capabilities: []\n"


def _given(spouse: int, line_275: str | None = None, typed: str | None = None) -> list[Any]:
    kinds = artifact_kinds()
    given = [Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), spouse)]
    if line_275 is not None:
        given.append(Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(line_275)))
    if typed is not None:
        given.append(Artifact(TP1_CREDITS_TRANSFERRED_BETWEEN_SPOUSES_LINE_431, D(typed)))
    return given


@pytest.mark.parametrize(
    ("spouse", "line_275", "typed", "expected"),
    [
        (1, "0", None, "2599.94"),
        (1, "10000", None, "1199.94"),
        (1, "0", "3000", "3000"),
        (1, "0", "100", "2599.94"),
        (0, None, None, "0"),
        (0, None, "100", "100"),
    ],
)
def test_line_431_is_the_more_of_the_input_and_the_spouse_credits(
    take_home_service: TakeHomeService,
    spouse: int,
    line_275: str | None,
    typed: str | None,
    expected: str,
) -> None:
    service = take_home_service(HEADER, _declaration(), *PARTS, *T1_BIRTH_YEAR_PARTS)
    (sheet,) = service.compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-QC"), 2025, tuple(_given(spouse, line_275, typed))
        )
    )[FORM]

    assert sheet.get(TP1_LINE_431).value == D(expected)


def test_the_part_is_one_greater_of_the_input_and_the_spouse_credits() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/greater_of",
        "title": "Credits transferred from one spouse to the other",
        "reference": "431",
        "unit": "ca/cad",
        "consumes": {
            "amounts": [
                "ca-qc/tp1_credits_transferred_between_spouses_line_431",
                "ca-qc/tp1_spouse_unused_credits_read_line_431",
            ]
        },
        "blank": {"amounts": "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(IDENTIFIER)

    assert kind is TP1_LINE_431
    assert isinstance(kind, AmountKind)
    assert kind.non_negative
