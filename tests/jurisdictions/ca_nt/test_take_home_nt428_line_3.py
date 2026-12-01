"""NT428 (2025) line 3, the lower bound of the column line 1 falls in, real parts.

Form text (Form NT428, CRA 5012-C, confirmed 2026-12-01 from the text version, compared with the
PDF): the four columns print "Line 3: 0.00", "51,964.00", "103,930.00" and "168,967.00" under
"Column 1: Line 1 is $51,964 or less", "Column 2: Line 1 is more than $51,964 but not more than
$103,930", "Column 3: Line 1 is more than $103,930 but not more than $168,967" and "Column 4: Line 1
is more than $168,967". A line 1 exactly at a column's upper bound is in that column.

The step is `core/bracket_column_lower_bound` over `ca-nt/brackets`, one step with no title.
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
from tax_engine.domain.trace import BracketColumnFigureLine
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_nt import nt428_support as s
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
LINES = (1, 3)
EXPORTS = (s.LINE_1, s.LINE_3)


def _sheet(tmp_path: Path, salary: str) -> Worksheet:
    return s.sheet(tmp_path, salary, LINES, EXPORTS)


def _part() -> Any:
    part = yaml.safe_load(s.part_path(3).read_text(encoding="utf-8"))
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": s.FORM_NAME}
    return part["capabilities"]


@pytest.mark.parametrize(("salary", "line_1"), [*s.CASES, *s.EDGES])
def test_line_3_is_the_lower_bound_of_the_column_line_1_falls_in(
    tmp_path: Path, salary: str, line_1: str
) -> None:
    assert s.taxable_income(D(salary)) == D(line_1)
    sheet = _sheet(tmp_path, salary)
    value = sheet.get(s.kind(s.LINE_3)).value

    assert value == s.column(D(line_1))[0]
    assert str(value) == str(s.column(D(line_1))[0])


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        ("20000", "0.00"),
        ("30000", "0.00"),
        ("52453.54", "0.00"),
        ("70000", "51964.00"),
        ("105004", "51964.00"),
        ("150000", "103930.00"),
        ("200000", "168967.00"),
        ("52453.55", "51964.00"),
        ("170041.01", "168967.00"),
    ],
)
def test_line_3_at_the_hand_figures(tmp_path: Path, salary: str, expected: str) -> None:
    assert _sheet(tmp_path, salary).get(s.kind(s.LINE_3)).value == D(expected)


@pytest.mark.parametrize("salary", s.ABOVE_TOP)
def test_line_3_has_no_blank_above_the_top_column(tmp_path: Path, salary: str) -> None:
    artifact = _sheet(tmp_path, salary).get(s.kind(s.LINE_3))

    assert not artifact.is_blank
    assert artifact.value == D("168967.00")


@pytest.mark.parametrize(("salary", "line_1"), s.CASES)
def test_the_trace_names_the_bracket_line_1_falls_in(
    tmp_path: Path, salary: str, line_1: str
) -> None:
    sheet = _sheet(tmp_path, salary)
    expected = s.column(D(line_1))[0]
    line = BracketColumnFigureLine(
        output=s.kind(s.LINE_3),
        base=s.kind(s.LINE_1),
        base_amount=D(line_1),
        name="lower bound",
        figure=expected,
    )

    assert line in sheet.trace
    assert (
        EnglishTraceRenderer()
        .render(line)
        .endswith(f"falls in the bracket that starts at {expected:.2f}.")
    )


def test_the_part_is_one_untitled_bracket_column_lower_bound_step_over_line_1() -> None:
    (step,) = _part()

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/bracket_column_lower_bound",
        "reference": "3",
        "unit": "ca/cad",
        "params": {"schedule": s.BRACKETS},
        "consumes": {"base": s.LINE_1},
        "produces": {"output": s.LINE_3},
    }


def test_line_3_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = northwest_territories_kinds()

    assert s.LINE_3 in kinds.identifiers()
    kind = kinds.kind(s.LINE_3)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is nt_catalog.NT428_BRACKET_LOWER_BOUND_LINE_3
