"""YT428 (2025) line 59, line 57 plus line 58, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 59: Line 57 plus line 58 =". Line 58 is always a
figure (0.00 for a salary-only filer), so line 59 is line 57: 0.00 / 280.59 / 2,619.67 at $20,000
/ $30,000 / $70,000. With a T691 amount of 1,000.00 (line 58 is 439.00) it is 439.00 at $20,000
and 719.59 at $30,000. The form prints no title for the line."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_59
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_59, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_59.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_59"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_tax_line_59": "0.00"}),
    ("30000", {}, {"ca-yt/yt428_tax_line_59": "280.59"}),
    ("70000", {}, {"ca-yt/yt428_tax_line_59": "2619.67"}),
    ("20000", {"ca/t691_minimum_amount": "1000.00"}, {"ca-yt/yt428_tax_line_59": "439.00"}),
    ("30000", {"ca/t691_minimum_amount": "1000.00"}, {"ca-yt/yt428_tax_line_59": "719.59"}),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_tax_line_59", YT428_TAX_LINE_59),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_59)
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: dict[str, str],
) -> None:
    sheet = _sheet(take_home_service, salary, given)

    for identifier, amount in expected.items():
        assert value(sheet, identifier) == D(amount)


def test_the_trace_is_one_sum_with_the_blank_parts_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [
        t
        for t in sheet.trace
        if isinstance(t, SumLine) and t.output is kinds.kind("ca-yt/yt428_tax_line_59")
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-yt/yt428_tax_line_57", D("280.59")),
        ("ca-yt/yt428_additional_tax_minimum_tax_line_58", D("0.00")),
    ]
    assert line.total == D("280.59")


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/sum",
                "reference": "59",
                "unit": "ca/cad",
                "params": {"rounding": "ca-yt/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-yt/yt428_tax_line_57",
                        "ca-yt/yt428_additional_tax_minimum_tax_line_58",
                    ]
                },
                "produces": {"output": "ca-yt/yt428_tax_line_59"},
            }
        ],
    }


@pytest.mark.parametrize(("identifier", "constant"), KINDS)
def test_each_kind_is_a_registered_non_negative_decimal_amount_kind(
    identifier: str, constant: AmountKind
) -> None:
    kind = yukon_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
