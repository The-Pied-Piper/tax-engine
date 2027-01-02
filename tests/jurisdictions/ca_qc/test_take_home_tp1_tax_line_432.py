"""Revenu Quebec TP-1 (2025) line 432, "Subtract line 431 from line 430 ... If the result is
negative, enter 0", as the Quebec take-home manifest wires it: one `core/subtract_not_below_zero`,
rounded half-up to the cent by `ca-qc/cent_rounding`. Line 431 is the spouse's unused credits, 0
without a spouse. The chain runs the real parts of lines 401 to 430 (see
`tp1_tax_support.py`). The expected figures are hand-computed from the printed lines, not a Revenu
Quebec example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import (
    SCHEDULE_B_LIVED_ALONE_LINE_20,
    TP1_LINE_430,
    TP1_LINE_432,
)
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_tax_support import (
    LINE_414_PARTS,
    LINE_430_CHAIN,
    LINE_431_PARTS,
    tax_sheet,
)

D = Decimal
FORM = "ca-qc/tp1_tax"
IDENTIFIER = "ca-qc/tp1_line_432"
EXPORTS = (IDENTIFIER,)
PART = "tp1_tax_line_432.yaml"
PARTS = (
    *LINE_430_CHAIN,
    *LINE_414_PARTS,
    "tp1_tax_line_425_inputs.yaml",
    "tp1_tax_line_425.yaml",
    "tp1_tax_line_430.yaml",
    *LINE_431_PARTS,
    PART,
)


@pytest.mark.parametrize(
    ("salary", "expected"), [("20000", "8.96"), ("70000", "7641.16"), ("200000", "38002.53")]
)
def test_line_432_with_line_431_blank_is_line_430(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    sheet = tax_sheet(take_home_service, salary, EXPORTS, PARTS)

    assert sheet.get(TP1_LINE_432).value == sheet.get(TP1_LINE_430).value
    assert str(sheet.get(TP1_LINE_432).value) == expected


@pytest.mark.parametrize(
    ("salary", "line_430", "expected"),
    [
        ("20000", "-288.96", "0.00"),
        ("70000", "7641.16", "7641.16"),
        ("200000", "38002.53", "38002.53"),
    ],
)
def test_line_432_for_a_person_living_alone_is_floored_at_zero(
    take_home_service: TakeHomeService, salary: str, line_430: str, expected: str
) -> None:
    given = Artifact(SCHEDULE_B_LIVED_ALONE_LINE_20, 1)
    sheet = tax_sheet(take_home_service, salary, EXPORTS, PARTS, given)

    assert str(sheet.get(TP1_LINE_430).value) == line_430
    assert str(sheet.get(TP1_LINE_432).value) == expected


def _spouse_without_income() -> list[Artifact[Any]]:
    kinds = artifact_kinds()
    return [
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D("0")),
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("0")),
    ]


def test_line_431_is_subtracted(take_home_service: TakeHomeService) -> None:
    sheet = tax_sheet(take_home_service, "70000", EXPORTS, PARTS, *_spouse_without_income())

    assert str(sheet.get(TP1_LINE_432).value) == "5041.22"


def test_a_line_431_above_line_430_gives_zero(take_home_service: TakeHomeService) -> None:
    sheet = tax_sheet(take_home_service, "20000", EXPORTS, PARTS, *_spouse_without_income())

    assert str(sheet.get(TP1_LINE_432).value) == "0.00"


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_floored_subtract_of_line_431_from_line_430() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/subtract_not_below_zero",
        "reference": "432",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "amount": "ca-qc/tp1_line_430",
            "less": "ca-qc/tp1_line_431",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(IDENTIFIER)

    assert kind is TP1_LINE_432
    assert isinstance(kind, AmountKind)
    assert kind.non_negative
