"""NT479 (2025) line 2, the total of the amounts claimed on T1 lines 24400 and 25000.

Form text (Form NT479, CRA 5012-TC): "Line 2: Enter the total of amounts claimed on line 24400 and
line 25000 of your return." Both are optional T1 inputs (the Canadian Armed Forces personnel and
police deduction and the other payments deduction), blank for a salary-only filer and read as 0
with a "left blank, taken as 0" row each. The T1 deductions form exports them (`ca/t1_line_24400`,
`ca/t1_line_25000`) and the step reads each export as a record list; the printed total is a
core/sum in line order, rounded to the cent. By hand: 1,000.00 + 735.00 = 1,735.00."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tests.jurisdictions.ca_nt import nt479_support as s

D = Decimal
BLANK_ROW = "left blank, taken as 0"


@pytest.mark.parametrize(
    ("line_24400", "line_25000", "expected"),
    [
        (None, None, "0.00"),
        ("1000", None, "1000.00"),
        (None, "735", "735.00"),
        ("1000", "735", "1735.00"),
    ],
)
def test_line_2_totals_lines_24400_and_25000_with_a_blank_read_as_0(
    tmp_path: Path, line_24400: str | None, line_25000: str | None, expected: str
) -> None:
    result = s.sheet(tmp_path, "30000", t1_24400=line_24400, t1_25000=line_25000)

    assert s.figure(result, s.LINE_2) == D(expected)


def test_each_blank_line_prints_its_own_left_blank_row_and_given_lines_print_none(
    tmp_path: Path,
) -> None:
    blank = EnglishTraceRenderer().render_all(s.sheet(tmp_path, "30000").trace)
    # Every T1 input of the form is given here, so those rows are not printed.
    given = EnglishTraceRenderer().render_all(
        s.sheet(tmp_path / "given", "30000", t1_24400="1000", t1_25000="735", t1_25600="500").trace
    )

    # The spouse inputs (lines 15 and 18) are blank here too and print rows, so compare counts.
    blank_rows = [row for row in blank if BLANK_ROW in row.lower()]
    given_rows = [row for row in given if BLANK_ROW in row.lower()]
    assert len(blank_rows) - len(given_rows) >= 2


def test_line_2_is_a_sum_that_reads_the_two_t1_exports_in_line_order() -> None:
    (step,) = s.steps(reference="2")
    records = [
        each["consumes"]["records"]
        for each in s.steps(name="core/record_total")
        if each["produces"]["output"] in step["consumes"]["parts"]
    ]

    assert step["name"] == "core/sum"
    assert step["unit"] == "ca/cad"
    assert step["params"] == {"rounding": s.CENT_ROUNDING}
    assert step["produces"] == {"output": s.LINE_2}
    assert records == [
        "ca/t1_deductions_from_net_income.t1_line_24400",
        "ca/t1_deductions_from_net_income.t1_line_25000",
    ]
