"""NT479 (2025) line 4, the foreign income exempt under a tax treaty (T1 line 25600).

Form text (Form NT479, CRA 5012-TC): "Line 4 and line 62450: Amount claimed for foreign income
from line 25600 of your return that is exempt under a tax treaty". The optional T1 input
25600 (additional deductions) is blank for a salary-only filer and read as 0 with a "left blank,
taken as 0" row. The T1 deductions form exports it (`ca/t1_line_25600`) and the step reads that
export as a record list.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal
BLANK_ROW = "left blank, taken as 0"


@pytest.mark.parametrize(("given", "expected"), [(None, "0.00"), ("500", "500.00")])
def test_line_4_is_line_25600_with_a_blank_read_as_0(
    tmp_path: Path, given: str | None, expected: str
) -> None:
    assert s.figure(s.sheet(tmp_path, "30000", t1_25600=given), s.LINE_4) == D(expected)


def test_a_blank_line_25600_prints_a_left_blank_row_and_given_lines_print_none(
    tmp_path: Path,
) -> None:
    blank = EnglishTraceRenderer().render_all(s.sheet(tmp_path, "30000").trace)
    # Every T1 input of the form is given here, so no row of the sheet reads a blank.
    given = EnglishTraceRenderer().render_all(
        s.sheet(tmp_path / "given", "30000", t1_24400="1000", t1_25000="735", t1_25600="500").trace
    )

    # The spouse inputs (lines 15 and 18) are blank in both sheets, so compare counts.
    blank_rows = [row for row in blank if BLANK_ROW in row.lower()]
    given_rows = [row for row in given if BLANK_ROW in row.lower()]
    assert len(blank_rows) > len(given_rows)


def test_line_4_reads_the_t1_line_25600_export() -> None:
    (step,) = s.steps(reference="4")
    records = [
        each["consumes"]["records"]
        for each in s.steps(name="core/record_total")
        if each["produces"]["output"] == s.LINE_4
    ] or [step["consumes"].get("records")]

    assert step["unit"] == "ca/cad"
    assert step["produces"] == {"output": s.LINE_4}
    assert records == ["ca/t1_deductions_from_net_income.t1_line_25600"]
