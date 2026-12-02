"""The English trace of NU479 (2025, lines 1 to 8) over the real parts.

Each row is the engine's wording for a step; the figures are by hand. Salary 20,000: line 1 and
line 5 are 19,835.00 and 2% of that is 396.70, under the 1,500.00 maximum. Salary 90,000: line 5
is 88,926.00, 2% is 1,778.52 and the maximum 1,500.00 is the lesser. Salary 30,000 with T1 lines
24400 of 1,000, 25000 of 735 and 25600 of 500: line 2 is 1,735.00, line 3 is 29,735.00 less
1,735.00 = 28,000.00, line 5 is 28,000.00 less 500.00 = 27,500.00.
"""

from __future__ import annotations

import re
from pathlib import Path

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tests.jurisdictions.ca_nu import nu479_support as s

CENT = "(rounded to the nearest cent)."


def _rows(
    tmp_path: Path,
    salary: str,
    t1_24400: str | None = None,
    t1_25000: str | None = None,
    t1_25600: str | None = None,
) -> list[str]:
    result = s.sheet(tmp_path, salary, t1_24400=t1_24400, t1_25000=t1_25000, t1_25600=t1_25600)
    return list(EnglishTraceRenderer().render_all(result.trace))


def test_below_the_maximum_the_rate_row_gives_the_credit_and_the_cap_row_keeps_it(
    tmp_path: Path,
) -> None:
    rows = _rows(tmp_path, "20000")

    assert f"2% of nu479 adjusted net income line 5 (19835.00) gives 396.70 {CENT}" in rows
    assert re.fullmatch(
        r"Lesser of .+ \(396\.70\) and the .+ \(CA\$1500\.00\) gives 396\.70 " + re.escape(CENT),
        [row for row in rows if row.startswith("Lesser of ")][-1],
    )


def test_above_the_maximum_the_cap_row_gives_1500(tmp_path: Path) -> None:
    rows = _rows(tmp_path, "90000")

    assert f"2% of nu479 adjusted net income line 5 (88926.00) gives 1778.52 {CENT}" in rows
    assert re.fullmatch(
        r"Lesser of .+ \(1778\.52\) and the .+ \(CA\$1500\.00\) gives 1500\.00 " + re.escape(CENT),
        [row for row in rows if row.startswith("Lesser of ")][-1],
    )


def test_lines_3_and_5_read_not_below_0(tmp_path: Path) -> None:
    rows = _rows(tmp_path, "30000", t1_24400="1000", t1_25000="735", t1_25600="500")

    assert (
        "Nu479 net income line 1 (29735.00) less nu479 amounts claimed line 2 (1735.00), "
        f"not below 0, gives 28000.00 {CENT}"
    ) in rows
    assert (
        "Nu479 net income less amounts claimed line 3 (28000.00) less nu479 foreign income "
        f"exempt under treaty line 4 (500.00), not below 0, gives 27500.00 {CENT}"
    ) in rows


def test_blank_t1_lines_print_left_blank_rows_taken_as_0(tmp_path: Path) -> None:
    rows = _rows(tmp_path, "30000")

    assert len([row for row in rows if "left blank, taken as 0" in row.lower()]) >= 3
