"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part C line 37, "Family income (amount from line 14)", as
the Quebec take-home manifest wires it: one `core/record_total` over the line 14 export of
`ca-qc/schedule_b` (Part C is a split form, so it reads the form's export as a record list, as TP-1
line 361 reads line 34). The guide (TP-1.G-V, 2025-12, page 50, line 381) adds the amount on line
275 of the spouse's return to the income. Line 14 is line 275 (18,635.00 at a salary of $20,000,
67,915.00 at $70,000) plus the partner's line 275; the expected figures are hand-computed, not an
official example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_LINE_37
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import FORM, LINE_37, LINE_37_PARTS
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_credits_support import chain_sheet

D = Decimal
PART = "schedule_b_part_c_line_37.yaml"


@pytest.mark.parametrize(
    ("salary", "partner", "expected"),
    [("20000", None, "18635.00"), ("70000", "10000.50", "77915.50")],
)
def test_line_37_is_schedule_b_line_14(
    take_home_service: TakeHomeService, salary: str, partner: str | None, expected: str
) -> None:
    kinds = artifact_kinds()
    given = (
        ()
        if partner is None
        else (
            Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)),
            Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), D(partner)),
            Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        )
    )
    sheet = chain_sheet(take_home_service, salary, (LINE_37,), LINE_37_PARTS, *given, name=FORM)

    assert str(sheet.get(quebec_kinds().kind(LINE_37)).value) == expected


def test_the_part_is_one_record_total_over_the_schedule_b_line_14_export() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Family income (amount from line 14)",
            "reference": "37",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/schedule_b.schedule_b_line_14"},
            "produces": {"output": LINE_37},
        }
    ]


def test_the_real_schedule_b_declaration_exports_line_14() -> None:
    declaration: dict[str, Any] = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_b.yaml").read_text(encoding="utf-8")
    )

    assert "ca-qc/schedule_b_line_14" in declaration["form"]["exports"]


def test_the_output_kind_is_a_registered_signed_amount() -> None:
    kind = quebec_kinds().kind(LINE_37)

    assert kind is SCHEDULE_B_LINE_37
    assert isinstance(kind, AmountKind)
    assert not kind.non_negative
