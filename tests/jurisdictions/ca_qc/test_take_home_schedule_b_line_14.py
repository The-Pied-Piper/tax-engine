"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part A line 14, "Add lines 10 and 12. Family income", as
the Quebec take-home manifest wires it: one `core/sum`, rounded half-up to the cent by
`ca-qc/cent_rounding`, line 12 being 0 where no partner net income is given. The expected figures
are hand-computed from the printed lines (line 10 is line 275, 18,635.00 / 67,915.00 / 197,506.00 at
a salary of 20,000 / 70,000 / 200,000, plus the partner's net income), not a Revenu Quebec example.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_LINE_14
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_support import schedule_b_sheet
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
PART = "schedule_b_line_14.yaml"
FORM = "ca-qc/schedule_b"
IDENTIFIER = "ca-qc/schedule_b_line_14"
EXPORTS = (IDENTIFIER,)
PARTS = ("schedule_b_line_10.yaml", "schedule_b_line_12.yaml", PART)


@pytest.mark.parametrize(
    ("salary", "partner", "expected"),
    [
        ("20000", None, "18635.00"),
        ("70000", None, "67915.00"),
        ("70000", "0", "67915.00"),
        ("70000", "10000.50", "77915.50"),
        # A partner's loss gives a line 275 of 0.
        ("200000", "-500", "197506.00"),
    ],
)
def test_line_14_adds_the_partner_net_income_to_line_10(
    take_home_service: TakeHomeService, salary: str, partner: str | None, expected: str
) -> None:
    given = (
        ()
        if partner is None
        else (
            Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)),
            Artifact(
                artifact_kinds().kind("ca-qc/spouse_net_income_line_275"), max(D(partner), D(0))
            ),
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1),
        )
    )
    value = schedule_b_sheet(take_home_service, salary, EXPORTS, PARTS, *given).get(
        SCHEDULE_B_LINE_14
    )

    assert str(value.value) == expected


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_sum_of_line_10_and_line_12() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/sum",
        "title": "Family income",
        "reference": "14",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-qc/schedule_b_line_10",
                "ca-qc/schedule_b_spouse_net_income_line_12_not_below_zero",
            ]
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_signed_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SCHEDULE_B_LINE_14
    assert isinstance(SCHEDULE_B_LINE_14, AmountKind)
    assert not SCHEDULE_B_LINE_14.non_negative
