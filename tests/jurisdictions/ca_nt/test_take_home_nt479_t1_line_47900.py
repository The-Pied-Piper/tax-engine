"""T1 General 2025 (5006-R, Northwest Territories) line 47900 "Provincial or territorial credits",
from the salary alone.

Form NT479 (CRA 5012-TC): the form supplies its line 21 (the Northwest Territories credit, "Enter
this amount on line 47900 of your return") as `ca/provincial_credits.amount`, so the T1 part reads
it through core/record_total into `ca/provincial_credits_line_47900`. The test composes the real
salary, Schedule 8, T1 and NT479 parts, the real `nt479.yaml` and the real T1 part under test; the
T1 form declaration, exporting line 47900, is made up here. By hand: 20,000 gives 409.94 (line 13;
line 20 is 0.00) and 70,000 gives 942.00 (line 12 is 975.35, capped)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest

from tax_engine.domain.trace import BlankPassedOnLine
from tests.jurisdictions.ca_nt import nt479_support as s
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds

D = Decimal
T1_FORM = "ca/t1_tax_and_credits"
LINE_47900 = "ca/provincial_credits_line_47900"
T1_DECLARATION = dedent(f"""\
    form:
      name: {T1_FORM}
      required: true
      exports:
        - {LINE_47900}
    """)


@pytest.mark.parametrize(("salary", "credit"), [("20000", "409.94"), ("70000", "942.00")])
def test_line_47900_carries_the_nt479_credit(tmp_path: Path, salary: str, credit: str) -> None:
    sheets = s.worksheets(
        tmp_path,
        salary,
        real_form=True,
        federal=("t1_tax_and_credits_line_47900.yaml",),
        declarations=(T1_DECLARATION,),
    )
    (t1,) = sheets[T1_FORM]
    (nt479,) = sheets[s.FORM_NAME]

    line_47900 = t1.get(northwest_territories_kinds().kind(LINE_47900))
    assert s.figure(nt479, s.LINE_21) == D(credit)
    assert not line_47900.is_blank
    assert line_47900.value == D(credit)
    assert not [line for line in t1.trace if isinstance(line, BlankPassedOnLine)]
