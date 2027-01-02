"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part C line 40: "Subtract line 39 from line 36. If the
result is negative, enter 0. Carry this amount to line 381 of your return. Medical expenses = 40".
One `core/subtract_not_below_zero`, rounded half-up to the cent through `ca-qc/cent_rounding`; the
form exports it for TP-1 line 381. The real declaration of the split form keeps Schedule B's printed
title. The chain runs the real Schedule B and Schedule K parts (see `schedule_b_part_c_support.py`).
The expected figures are hand-computed from the printed lines, not an official example:

- $20,000, typed line 36 of 1,000.25 (no premium: Schedule K line 90 is 0.00): line 36 1,000.25,
  line 37 18,635.00, line 39 559.05, so line 40 is 441.20.
- $20,000, nothing typed: line 36 0.00 is below line 39 (559.05), so line 40 is 0.00.
- $70,000, single, nothing typed: line 36 is the premium 755.00, below line 39 (67,915.00 x 3% =
  2,037.45), so line 40 is 0.00.
- $70,000, partner line 275 of 10,000.50, typed 3,000.50: line 36 is 3,000.50 + 755.00 + 755.00 =
  4,510.50, line 37 77,915.50, line 39 2,337.47 (2,337.465 rounded half-up), so line 40 is 2,173.03.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_LINE_40
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import (
    DECLARATION,
    FORM,
    LINE_36,
    LINE_36_TYPED,
    LINE_39,
    LINE_40,
    LINE_40_PARTS,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_credits_support import chain_sheet

D = Decimal
PART = "schedule_b_part_c_line_40.yaml"


def _partner(line_275: str) -> tuple[Artifact[Any], ...]:
    kinds = artifact_kinds()
    return (
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(line_275)),
        Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(line_275)),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
    )


@pytest.mark.parametrize(
    ("salary", "typed", "partner", "expected"),
    [
        ("20000", "1000.25", None, "441.20"),
        ("20000", None, None, "0.00"),
        ("70000", None, None, "0.00"),
        ("70000", "3000.50", "10000.50", "2173.03"),
    ],
)
def test_line_40_is_line_36_less_line_39_not_below_zero(
    take_home_service: TakeHomeService,
    salary: str,
    typed: str | None,
    partner: str | None,
    expected: str,
) -> None:
    given: list[Artifact[Any]] = []
    if typed is not None:
        given.append(Artifact(quebec_kinds().kind(LINE_36_TYPED), D(typed)))
    if partner is not None:
        given.extend(_partner(partner))
    sheet = chain_sheet(take_home_service, salary, (LINE_40,), LINE_40_PARTS, *given, name=FORM)

    assert str(sheet.get(quebec_kinds().kind(LINE_40)).value) == expected


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_subtract_not_below_zero_of_lines_36_and_39() -> None:
    part = _part(PART)

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "title": "Medical expenses",
            "reference": "40",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {"amount": LINE_36, "less": LINE_39},
            "produces": {"output": LINE_40},
        }
    ]


def test_the_form_is_schedule_bs_split_part_with_the_printed_title_exporting_line_40() -> None:
    assert _part(DECLARATION) == {
        "form": {
            "name": FORM,
            "title": "Schedule B: Tax Relief Measures",
            "required": True,
            "exports": [LINE_40],
        },
        "capabilities": [],
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(LINE_40)

    assert kind is SCHEDULE_B_LINE_40
    assert isinstance(kind, AmountKind)
    assert kind.non_negative
