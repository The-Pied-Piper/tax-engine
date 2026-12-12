"""SK428 (2025) line 12, the spouse's or common-law partner's net income.

Form text (Form SK428, CRA 5008-c-25e.txt): "Line 12: Your spouse's or common-law partner's net
income from line 23600 of their return". It is the figure Schedule 5 line 4 asks for, so line 12
reads Schedule 5's export (`ca/schedule_5.spouse_net_income_line_4_if_spouse`) and never asks
again. It is signed, and a request that gives no figure leaves it blank.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_sk import sk428_credits_support as s
from tests.jurisdictions.ca_sk.support import saskatchewan_kinds

D = Decimal
LINES = ("sk428_credits_line_12.yaml",)
LINE_12 = "ca-sk/sk428_spouse_net_income_line_12"
EXPORTS = (LINE_12,)


def _spouse(answer: int) -> Artifact[int]:
    return Artifact(
        saskatchewan_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), answer
    )


def _sheet(tmp_path: Path, partner: str | None, spouse: int = 1) -> Worksheet:
    kind = saskatchewan_kinds().kind("ca/spouse_net_income_line_4")
    given = () if partner is None else (Artifact(kind, D(partner)), _spouse(spouse))
    return s.sheet(tmp_path, "70000", LINES, EXPORTS, given)


@pytest.mark.parametrize("partner", ["0", "20000.50", "-500"])
def test_line_12_is_the_partner_net_income_schedule_5_holds(tmp_path: Path, partner: str) -> None:
    assert s.value(_sheet(tmp_path, partner), LINE_12) == D(partner)


def test_line_12_is_blank_when_the_partner_net_income_is_given_for_no_spouse(
    tmp_path: Path,
) -> None:
    assert _sheet(tmp_path, "20000", spouse=0).get(saskatchewan_kinds().kind(LINE_12)).is_blank


def test_line_12_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    assert _sheet(tmp_path, None).get(saskatchewan_kinds().kind(LINE_12)).is_blank
