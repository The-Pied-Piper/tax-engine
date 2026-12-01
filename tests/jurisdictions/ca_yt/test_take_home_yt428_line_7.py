"""YT428 (2025) line 7, the printed figure of the column line 1 falls in, real parts.

Form text (Form YT428, CRA 5011-C, confirmed 2026-12-01 from the text version, compared with the
PDF): the five columns print "Line 7:" 0.00, 3,672.00, 8,835.75, 15,717.14 and
56,948.24. The step takes the printed figure of the column line 1 falls in
(`core/bracket_column_tax_at_start`), never computed
from the rates; the form prints no title for line 7. Checked, never used to compute: 57,375 x 6.4% =
3,672.00; + 57,375 x 9% = 8,835.75; + 63,132 x 10.9% = 15,717.138; + 322,118 x 12.8% = 56,948.242;
the printed figures agree with the form's own chain."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt.catalog as yt_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import BracketColumnFigureLine
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_yt import yt428_support as s
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
LINES = (1, 7)
EXPORTS = (s.LINE_1, s.LINE_7)


def _sheet(tmp_path: Path, salary: str) -> Worksheet:
    return s.sheet(tmp_path, salary, LINES, EXPORTS)


def _part() -> Any:
    part = yaml.safe_load(s.part_path(7).read_text(encoding="utf-8"))
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": s.FORM_NAME}
    return part["capabilities"]


@pytest.mark.parametrize(("salary", "line_1"), [*s.CASES, *s.EDGES])
def test_line_7_is_the_printed_figure_of_the_column_line_1_falls_in(
    tmp_path: Path, salary: str, line_1: str
) -> None:
    value = _sheet(tmp_path, salary).get(s.kind(s.LINE_7)).value

    assert value == s.column(D(line_1))[2]
    assert str(value) == str(s.column(D(line_1))[2])


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        ("20000", "0.00"),
        ("30000", "0.00"),
        ("66030.30", "0.00"),
        ("70000", "3672.00"),
        ("123854", "3672.00"),
        ("150000", "8835.75"),
        ("200000", "15717.14"),
        ("300000", "15717.14"),
        ("600000", "56948.24"),
    ],
)
def test_line_7_at_the_hand_figures(tmp_path: Path, salary: str, expected: str) -> None:
    value = _sheet(tmp_path, salary).get(s.kind(s.LINE_7)).value

    assert value == D(expected)
    assert str(value) == expected


@pytest.mark.parametrize("salary", s.ABOVE_TOP)
def test_line_7_has_no_blank_above_the_top_column(tmp_path: Path, salary: str) -> None:
    artifact = _sheet(tmp_path, salary).get(s.kind(s.LINE_7))

    assert not artifact.is_blank
    assert artifact.value == D("56948.24")


@pytest.mark.parametrize(("salary", "line_1"), s.CASES)
def test_the_trace_names_the_tax_at_start_of_the_bracket_line_1_falls_in(
    tmp_path: Path, salary: str, line_1: str
) -> None:
    sheet = _sheet(tmp_path, salary)
    expected = s.column(D(line_1))[2]
    line = BracketColumnFigureLine(
        output=s.kind(s.LINE_7),
        base=s.kind(s.LINE_1),
        base_amount=D(line_1),
        name="tax at start",
        figure=expected,
    )

    assert line in sheet.trace
    assert (
        EnglishTraceRenderer()
        .render(line)
        .endswith(f"falls in a bracket with {expected:.2f} of tax on the income below it.")
    )


def test_the_part_is_one_untitled_bracket_column_tax_at_start_step_over_line_1() -> None:
    (step,) = _part()

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/bracket_column_tax_at_start",
        "reference": "7",
        "unit": "ca/cad",
        "params": {"schedule": s.BRACKETS},
        "consumes": {"base": s.LINE_1},
        "produces": {"output": s.LINE_7},
    }


def test_line_7_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = yukon_kinds()

    assert s.LINE_7 in kinds.identifiers()
    kind = kinds.kind(s.LINE_7)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is yt_catalog.YT428_BRACKET_TAX_AT_START_LINE_7
