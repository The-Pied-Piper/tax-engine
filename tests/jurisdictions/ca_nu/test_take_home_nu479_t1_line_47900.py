"""T1 General 2025 (5014-R, Nunavut) line 47900 "Provincial or territorial credits", from the salary
alone.

Form NU479 (CRA 5014-TC): the form supplies its line 14 (the total cost of living tax credit, line
8 plus the single-parent supplement of line 13) as `ca/provincial_credits.amount`, so the T1 part
reads it through core/record_total into `ca/provincial_credits_line_47900`. The test composes the
real salary, Schedule 8, T1 and NU479 parts, the real `nu479.yaml` and the real T1 part under
test; the T1 form declaration, exporting line 47900, is made up here. By hand: 20,000 gives 396.70
(2% of 19,835.00) and 90,000 gives 1,500.00 (2% of 88,926.00 is 1,778.52, capped)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest

from tax_engine.domain.trace import BlankPassedOnLine
from tests.jurisdictions.ca_nu import nu479_support as s
from tests.jurisdictions.ca_nu.support import nunavut_kinds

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


@pytest.mark.parametrize(("salary", "credit"), [("20000", "396.70"), ("90000", "1500.00")])
def test_line_47900_carries_the_nu479_credit(tmp_path: Path, salary: str, credit: str) -> None:
    sheets = s.worksheets(
        tmp_path,
        salary,
        real_form=True,
        federal=("t1_tax_and_credits_line_47900.yaml",),
        declarations=(T1_DECLARATION,),
    )
    (t1,) = sheets[T1_FORM]
    (nu479,) = sheets[s.FORM_NAME]

    line_47900 = t1.get(nunavut_kinds().kind(LINE_47900))
    assert s.figure(nu479, s.LINE_14) == D(credit)
    assert not line_47900.is_blank
    assert line_47900.value == D(credit)
    assert not [line for line in t1.trace if isinstance(line, BlankPassedOnLine)]
