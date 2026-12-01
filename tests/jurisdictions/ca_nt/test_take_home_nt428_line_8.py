"""NT428 (2025) line 8, the Northwest Territories tax on taxable income, real parts.

Form text (Form NT428, CRA 5012-C, confirmed 2026-12-01 from the text version, compared with the PDF
5012-c-25e): "Line 6 plus line 7 Northwest Territories tax on taxable income" and "Enter the amount
from line 8 on line 52". Line 8 is a `core/sum` over lines 6 and 7 with `ca-nt/cent_rounding`,
titled "Northwest Territories tax on taxable income". Line 52 is a copy of line 8 and has no step:
the later lines read line 8 directly (as Saskatchewan's line 58 does).

Hand figures (the ticket's): 20,000 gives 19,835.00 x 5.9% = 1,170.265, printed 1,170.27; 30,000
gives 29,735.00 x 5.9% = 1,754.365, printed 1,754.37; 70,000 gives 17,371.00 x 8.6% = 1,493.91 plus
3,065.88 = 4,559.79. Also hand-computed: 100,000 gives 46,962.00 x 8.6% = 4,038.73 plus 3,065.88 =
7,104.61; 150,000 gives 44,996.00 x 12.2% = 5,489.51 plus 7,534.95 = 13,024.46; 200,000 gives
29,959.00 x 14.05% = 4,209.24 plus 15,469.47 = 19,678.71. At a bound value line 1 is in the lower
column, so line 8 is its full-column tax (line 6, printed to the cent) plus its line 7: 3,065.88 at
51,964; 7,534.96 at 103,930 (4,469.08 + 3,065.88); 15,469.46 at 168,967 (7,934.51 + 7,534.95), the
ticket's figures.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt.catalog as nt_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.trace import SumLine
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_nt import nt428_support as s
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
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
    ("20000", "1170.27"),
    ("30000", "1754.37"),
    ("40000", "2338.47"),
    ("70000", "4559.79"),
    ("100000", "7104.61"),
    ("150000", "13024.46"),
    ("200000", "19678.71"),
]
# The bound values: line 1 exactly at 51,964 / 103,930 / 168,967 (the lower column), and one cent
# more (the next column).
BOUNDS = [
    ("52453.54", "3065.88"),
    ("52453.55", "3065.88"),
    ("105004", "7534.96"),
    ("105004.01", "7534.95"),
    ("170041", "15469.46"),
    ("170041.01", "15469.47"),
    ("52454.55", "3065.97"),
    ("105005", "7535.07"),
    ("170042", "15469.61"),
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

    assert sheet.title(label) == "Northwest Territories tax on taxable income"
    assert sheet.reference(label) == "8"


def test_the_trace_adds_line_6_and_line_7_at_70000(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000")

    line = SumLine(
        output=s.kind(s.LINE_8),
        parts=((s.kind(s.LINE_6), D("1493.91")), (s.kind(s.LINE_7), D("3065.88"))),
        rounding=s.parameter_source().get(s.ROUNDING, 2025, ROUNDING_ONLY).rounding,
        total=D("4559.79"),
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
    assert "1493.91" in text
    assert "3065.88" in text
    assert text.endswith("4559.79 (rounded to the nearest cent).")


def test_the_part_is_one_titled_sum_step_over_lines_6_and_7() -> None:
    (step,) = _part()

    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "title": "Northwest Territories tax on taxable income",
        "reference": "8",
        "unit": "ca/cad",
        "params": {"rounding": s.ROUNDING},
        "consumes": {"parts": [s.LINE_6, s.LINE_7]},
        "produces": {"output": s.LINE_8},
    }


def test_line_8_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = northwest_territories_kinds()

    assert s.LINE_8 in kinds.identifiers()
    kind = kinds.kind(s.LINE_8)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is nt_catalog.NT428_TAX_ON_TAXABLE_INCOME_LINE_8
