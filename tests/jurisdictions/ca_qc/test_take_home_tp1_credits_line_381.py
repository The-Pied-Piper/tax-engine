"""Revenu Quebec TP-1 (2025) line 381, "Medical expenses. Complete Schedule B." (TP-1.D-V, 2025-12,
page 4), as the Quebec take-home manifest wires it: one `core/record_total` over the line 40 export
of `ca-qc/schedule_b_part_c` (Schedule B Part C: "Carry this amount to line 381 of your return").
Line 381 is no longer an optional input. The chain runs the real Schedule B and Schedule K parts
(see `schedule_b_part_c_support.py`) at a salary of $20,000, where line 275 is 18,635.00 and 3% of
it is 559.05: a typed line 36 of 759.61 gives 759.61 - 559.05 = 200.56, and nothing typed gives 0.00
(the premium is 0.00 at that salary). The expected figures are hand-computed, not an official
example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import TP1_LINE_381
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import (
    FORM as PART_C_FORM,
)
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import (
    LINE_36_TYPED,
    LINE_381_PARTS,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_credits_support import chain_sheet

D = Decimal
PART = "tp1_credits_line_381.yaml"
FORM = "ca-qc/tp1_credits"
IDENTIFIER = "ca-qc/tp1_line_381"


@pytest.mark.parametrize(("typed", "expected"), [("759.61", "200.56"), (None, "0.00")])
def test_line_381_is_schedule_b_line_40(
    take_home_service: TakeHomeService, typed: str | None, expected: str
) -> None:
    given = () if typed is None else (Artifact(quebec_kinds().kind(LINE_36_TYPED), D(typed)),)
    sheet = chain_sheet(take_home_service, "20000", (IDENTIFIER,), LINE_381_PARTS, *given)

    assert str(sheet.get(quebec_kinds().kind(IDENTIFIER)).value) == expected


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_record_total_over_the_part_c_line_40_export() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Medical expenses",
            "reference": "381",
            "unit": "ca/cad",
            "consumes": {"records": f"{PART_C_FORM}.schedule_b_line_40"},
            "produces": {"output": IDENTIFIER},
        }
    ]


def test_no_part_declares_line_381_as_an_input_any_more() -> None:
    declared: list[Any] = []
    for path in QUEBEC_PARTS.glob("*.yaml"):
        declared.extend(
            item["name"]
            for item in (yaml.safe_load(path.read_text("utf-8")) or {}).get("inputs", [])
        )

    assert IDENTIFIER not in declared


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(IDENTIFIER)

    assert kind is TP1_LINE_381
    assert isinstance(kind, AmountKind)
    assert kind.non_negative
