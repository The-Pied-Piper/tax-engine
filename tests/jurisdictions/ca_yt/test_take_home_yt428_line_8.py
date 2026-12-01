"""YT428 (2025) line 8, the Yukon tax on taxable income, real parts.

Form text (Form YT428, CRA 5011-C, confirmed 2026-12-01 from the text version, compared with the PDF
5011-c-25e): "Line 6 plus line 7 Yukon tax on taxable income" and "Enter the amount
from line 8 on line 52". Line 8 is a `core/sum` over lines 6 and 7 with `ca-yt/cent_rounding`,
titled "Yukon tax on taxable income". Line 52 is a copy of line 8 and has no step:
the later lines read line 8 directly (as Saskatchewan's line 58 does).

Hand figures (the ticket's, recomputed with the northern residents deduction of 365 days and 365
additional days): 20,000 gives 15,868.00 x 6.4% = 1,015.552, printed 1,015.55; 30,000 gives
23,788.00 x 6.4% = 1,522.432, printed 1,522.43; 70,000 gives 3,930.00 x 9% = 353.70 plus 3,672.00 =
4,025.70. Also hand-computed: 100,000 gives 33,521.00 x 9% = 3,016.89 plus 3,672.00 = 6,688.89;
150,000 gives 26,146.00 x 10.9% = 2,849.91 plus 8,835.75 = 11,685.66; 200,000 gives 13,014.00 x
12.8% = 1,665.79 plus 15,717.14 = 17,382.93; 600,000 gives 90,896.00 x 15% = 13,634.40 plus
56,948.24 = 70,582.64. At a bound value line 1 is in the lower column, so line 8 is its full-column
tax (line 6, printed to the cent) plus its line 7: 3,672.00 at 57,375; 8,835.75 at 114,750 (5,163.75
+ 3,672.00); 15,717.14 at 177,882 (6,881.39 + 8,835.75); 56,948.24 at 500,000 (41,231.10 +
15,717.14), each equal to the next column's line 7.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt.catalog as yt_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.trace import SumLine
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_yt import yt428_support as s
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
LINES = (1, 3, 4, 5, 6, 7, 8)
EXPORTS = (s.LINE_6, s.LINE_7, s.LINE_8)


def _sheet(tmp_path: Path, salary: str) -> Worksheet:
    return s.sheet(tmp_path, salary, LINES, EXPORTS)


def _part() -> Any:
    part = yaml.safe_load(s.part_path(8).read_text(encoding="utf-8"))
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": s.FORM_NAME}
    return part["capabilities"]


HAND = [
    ("20000", "1015.55"),
    ("30000", "1522.43"),
    ("40000", "2029.31"),
    ("70000", "4025.70"),
    ("100000", "6688.89"),
    ("150000", "11685.66"),
    ("200000", "17382.93"),
    ("300000", "30182.93"),
    ("600000", "70582.64"),
]
# The bound values: line 1 exactly at 57,375 / 114,750 / 177,882 / 500,000 (the lower column), and
# one cent more (the next column).
BOUNDS = [
    ("66030.30", "3672.00"),
    ("66030.31", "3672.00"),
    ("123854", "8835.75"),
    ("123854.01", "8835.75"),
    ("186986", "15717.14"),
    ("186986.01", "15717.14"),
    ("509104", "56948.24"),
    ("509104.01", "56948.24"),
    ("66031.31", "3672.09"),
    ("123855", "8835.86"),
    ("186987", "15717.27"),
    ("509105", "56948.39"),
]


@pytest.mark.parametrize(("salary", "expected"), [*HAND, *BOUNDS])
def test_line_8_is_the_tax_on_taxable_income(tmp_path: Path, salary: str, expected: str) -> None:
    # The form's arithmetic in Decimal is checked before the engine is asked.
    assert s.derived(D(salary))[s.LINE_8] == D(expected)
    value = _sheet(tmp_path, salary).get(s.kind(s.LINE_8)).value

    assert value == D(expected)
    assert isinstance(value, Decimal)
    assert str(value) == expected


@pytest.mark.parametrize(("salary", "expected"), HAND)
def test_line_8_equals_line_6_plus_line_7_exactly(
    tmp_path: Path, salary: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, salary)
    six, seven = sheet.get(s.kind(s.LINE_6)).value, sheet.get(s.kind(s.LINE_7)).value
    assert isinstance(six, Decimal)
    assert isinstance(seven, Decimal)

    assert sheet.get(s.kind(s.LINE_8)).value == six + seven


@pytest.mark.parametrize("salary", s.ABOVE_TOP)
def test_line_8_has_no_blank_above_the_top_column(tmp_path: Path, salary: str) -> None:
    artifact = _sheet(tmp_path, salary).get(s.kind(s.LINE_8))

    assert not artifact.is_blank
    assert artifact.value == s.derived(D(salary))[s.LINE_8]


def test_the_sheet_prints_the_title_and_the_reference_of_line_8(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000")
    label = s.kind(s.LINE_8).label

    assert sheet.title(label) == "Yukon tax on taxable income"
    assert sheet.reference(label) == "8"


def test_the_trace_adds_line_6_and_line_7_at_70000(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000")

    line = SumLine(
        output=s.kind(s.LINE_8),
        parts=((s.kind(s.LINE_6), D("353.70")), (s.kind(s.LINE_7), D("3672.00"))),
        rounding=s.parameter_source().get(s.ROUNDING, 2025, ROUNDING_ONLY).rounding,
        total=D("4025.70"),
    )
    assert line in sheet.trace


def test_the_sum_reads_in_english_as_line_6_plus_line_7_with_its_rounding(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000")

    (line,) = [
        each
        for each in sheet.trace
        if isinstance(each, SumLine) and each.output is s.kind(s.LINE_8)
    ]
    text = EnglishTraceRenderer().render(line)

    assert " plus " in text
    assert "353.70" in text
    assert "3672.00" in text
    assert text.endswith("4025.70 (rounded to the nearest cent).")


def test_the_part_is_one_titled_sum_step_over_lines_6_and_7() -> None:
    (step,) = _part()

    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "title": "Yukon tax on taxable income",
        "reference": "8",
        "unit": "ca/cad",
        "params": {"rounding": s.ROUNDING},
        "consumes": {"parts": [s.LINE_6, s.LINE_7]},
        "produces": {"output": s.LINE_8},
    }


def test_line_8_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = yukon_kinds()

    assert s.LINE_8 in kinds.identifiers()
    kind = kinds.kind(s.LINE_8)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is yt_catalog.YT428_TAX_ON_TAXABLE_INCOME_LINE_8
