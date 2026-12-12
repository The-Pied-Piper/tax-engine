"""SK428 (2025) line 15, the eligible dependant's net income.

Form text (Form SK428, CRA 5008-c-25e.txt): "Line 15: Your eligible dependant's net income from
line 23600 of their return". It is the figure Schedule 5 line 30400 line 4 asks for, so line 15
reads Schedule 5's export (`ca/schedule_5.eligible_dependant_net_income_line_4`) and never asks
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
LINES = ("sk428_credits_line_15.yaml",)
LINE_15 = "ca-sk/sk428_eligible_dependant_net_income_line_15"
EXPORTS = (LINE_15,)


def _sheet(tmp_path: Path, dependant: str | None) -> Worksheet:
    kind = saskatchewan_kinds().kind("ca/eligible_dependant_net_income_line_4")
    given = () if dependant is None else (Artifact(kind, D(dependant)),)
    return s.sheet(tmp_path, "70000", LINES, EXPORTS, given)


@pytest.mark.parametrize("dependant", ["0", "20000.50", "-500"])
def test_line_15_is_the_dependant_net_income_schedule_5_holds(
    tmp_path: Path, dependant: str
) -> None:
    assert s.value(_sheet(tmp_path, dependant), LINE_15) == D(dependant)


def test_line_15_is_blank_when_no_dependant_net_income_is_given(tmp_path: Path) -> None:
    assert _sheet(tmp_path, None).get(saskatchewan_kinds().kind(LINE_15)).is_blank
