"""Quebec Schedule B (TP-1.D.B-V, 2025-12) Part C line 39, "Multiply line 37 by 3%." (line 37 times
"× 3%"), as the Quebec take-home manifest wires it: one `core/apply_rate` over line 37 at the shared
dataset `ca/medical_net_income_rate` (the printed 3%, as 5005-R line 112 reads it), whose rule
rounds the product half-up to the cent. Line 37 is 18,635.00 at a salary of $20,000 and, with a
partner whose line 275 is 10,000.50, 77,915.50 at $70,000. The expected figures are hand-computed:
18,635.00 x 3% = 559.05; 77,915.50 x 3% = 2,337.465, so 2,337.47.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_B_LINE_39
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import (
    FORM,
    LINE_37,
    LINE_39,
    LINE_39_PARTS,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_credits_support import chain_sheet

D = Decimal
PART = "schedule_b_part_c_line_39.yaml"


@pytest.mark.parametrize(
    ("salary", "partner", "expected"),
    [("20000", None, "559.05"), ("70000", "10000.50", "2337.47")],
)
def test_line_39_is_three_percent_of_line_37(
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
    sheet = chain_sheet(take_home_service, salary, (LINE_39,), LINE_39_PARTS, *given, name=FORM)

    assert str(sheet.get(quebec_kinds().kind(LINE_39)).value) == expected


def test_the_part_is_one_apply_rate_over_line_37_at_the_shared_medical_rate() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/apply_rate",
            "reference": "39",
            "unit": "ca/cad",
            "params": {"rate": "ca/medical_net_income_rate"},
            "consumes": {"base": LINE_37},
            "produces": {"output": LINE_39},
        }
    ]


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(LINE_39)

    assert kind is SCHEDULE_B_LINE_39
    assert isinstance(kind, AmountKind)
    assert kind.non_negative
