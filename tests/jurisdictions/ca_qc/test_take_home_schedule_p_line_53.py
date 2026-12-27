"""Quebec Schedule P (TP-1.D.P-V, 2025) Part C line 53, "Amount from line 275 of your spouse's
return (spouse on December 31, 2025)", as the Quebec take-home manifest wires it: line 275 of TP-1
is "If the result is negative, enter 0", so a partner's loss is 0 on this line."""

from __future__ import annotations

from typing import Any

import pytest

from tax_engine.domain.artifact import ArtifactKind
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import (
    T1_BIRTH_YEAR_PARTS,
    schedule_p_form,
    schedule_p_worksheet,
)

PARTS = (
    "schedule_p_spouse.yaml",
    "schedule_p_line_53.yaml",
    *T1_BIRTH_YEAR_PARTS,
)
LINE_53 = "ca-qc/schedule_p_spouse_net_income_line_53"
FORM = schedule_p_form(LINE_53)


def _kind(identifier: str) -> ArtifactKind[Any]:
    return artifact_kinds().kind(identifier)


@pytest.mark.parametrize(
    ("partner", "expected"),
    [("5000.50", "5000.50"), ("0", "0.00"), ("-500", "0.00")],
)
def test_line_53_reads_a_partner_loss_as_zero(
    take_home_service: TakeHomeService, partner: str, expected: str
) -> None:
    sheet = schedule_p_worksheet(
        take_home_service,
        FORM,
        PARTS,
        "70000",
        (_kind("ca/spouse_net_income_line_4"), partner),
        (_kind("ca-qc/spouse_net_income_line_275"), partner),
        (_kind("ca/spouse_or_common_law_partner_on_december_31"), "1"),
    )

    assert str(sheet.get(_kind(LINE_53)).value) == expected
