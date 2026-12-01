"""NU428 (2025) line 8, the Nunavut tax on taxable income, real parts.

Form text (Form NU428, CRA 5014-C, confirmed 2026-12-01 from the text version, compared with the PDF
5014-c-25e): "Line 6 plus line 7 Nunavut tax on taxable income" and "Enter the amount from line 8 on
line 53". Line 8 is a `core/sum` over lines 6 and 7 with `ca-nu/cent_rounding`, titled "Nunavut tax
on taxable income". Line 55 is a copy of line 8 and has no step: the later lines read line 8
directly (as Saskatchewan's line 58 does).

Hand figures (the ticket's): 20,000 gives 793.40; 30,000 gives 1,189.40; 70,000 gives 14,628.00 x 7%
= 1,023.96 plus 2,188.28 = 3,212.24; 200,000 gives 21,045.00 x 11.5% = 2,420.175, printed 2,420.18,
plus 12,179.82 = 14,600.00 (the ticket's 14,599.995 is printed 14,600.00 because line 6 is printed
to the cent first). Also hand-computed: 100,000 gives 44,219.00 x 7% = 3,095.33 plus 2,188.28 =
5,283.61; 150,000 gives 39,513.00 x 9% = 3,556.17 plus 6,017.70 = 9,573.87. At a bound value line 1
is in the lower column, so line 8 is its full-column tax (line 6, printed to the cent) plus its line
7, which equals the next column's line 7 here: the form's own figures, taken as printed.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu.catalog as nu_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.parameters.rounding_only import ROUNDING_ONLY
from tax_engine.domain.trace import SumLine
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_nu import nu428_support as s
from tests.jurisdictions.ca_nu.support import nunavut_kinds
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
    ("20000", "793.40"),
    ("30000", "1189.40"),
    ("40000", "1585.40"),
    ("70000", "3212.24"),
    ("100000", "5283.61"),
    ("150000", "9573.87"),
    ("200000", "14600.00"),
]
# The bound values: line 1 exactly at 54,707 / 109,413 / 177,881 (the lower column), and one cent
# more (the next column).
BOUNDS = [
    ("55224.24", "2188.28"),
    ("55224.25", "2188.28"),
    ("110487", "6017.70"),
    ("110487.01", "6017.70"),
    ("178955", "12179.82"),
    ("178955.01", "12179.82"),
    ("55225.25", "2188.35"),
    ("110488", "6017.79"),
    ("178956", "12179.94"),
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

    assert sheet.title(label) == "Nunavut tax on taxable income"
    assert sheet.reference(label) == "8"


def test_the_trace_adds_line_6_and_line_7_at_70000(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000")

    line = SumLine(
        output=s.kind(s.LINE_8),
        parts=((s.kind(s.LINE_6), D("1023.96")), (s.kind(s.LINE_7), D("2188.28"))),
        rounding=s.parameter_source().get(s.ROUNDING, 2025, ROUNDING_ONLY).rounding,
        total=D("3212.24"),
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
    assert "1023.96" in text
    assert "2188.28" in text
    assert text.endswith("3212.24 (rounded to the nearest cent).")


def test_the_part_is_one_titled_sum_step_over_lines_6_and_7() -> None:
    (step,) = _part()

    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "title": "Nunavut tax on taxable income",
        "reference": "8",
        "unit": "ca/cad",
        "params": {"rounding": s.ROUNDING},
        "consumes": {"parts": [s.LINE_6, s.LINE_7]},
        "produces": {"output": s.LINE_8},
    }


def test_line_8_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = nunavut_kinds()

    assert s.LINE_8 in kinds.identifiers()
    kind = kinds.kind(s.LINE_8)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is nu_catalog.NU428_TAX_ON_TAXABLE_INCOME_LINE_8
