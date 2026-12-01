"""YT428 (2025) line 52, line 50 plus line 51, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 50: Yukon tax on taxable income from line 8" and
"Line 52: Line 50 plus line 51 =". Line 50 is a copy of line 8 and has no step, so the sum reads
line 8. Line 51 is an optional input a salary-only filer leaves blank, read as 0, so line 52 is
line 8: 1,015.55 at $20,000, 1,522.43 at $30,000 and 4,025.70 at $70,000 (the ticket's 1,269.44 /
1,903.04 / 4,748.40 were figured before the northern residents deduction: it takes the lesser of
8,030.00 (365 days and 365 additional days) and 20% of net income off taxable income). With a line
51 of 100.10 at $20,000 the sum is 1,115.65. The form prints no title for the line."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_LINE_52
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_52, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_52.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_52"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_tax_line_52": "1015.55"}),
    ("30000", {}, {"ca-yt/yt428_tax_line_52": "1522.43"}),
    ("70000", {}, {"ca-yt/yt428_tax_line_52": "4025.70"}),
    (
        "20000",
        {"ca-yt/yt428_tax_on_split_income_line_51": "100.10"},
        {"ca-yt/yt428_tax_line_52": "1115.65"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_tax_line_52", YT428_TAX_LINE_52),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_52)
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
        if isinstance(t, SumLine) and t.output is kinds.kind("ca-yt/yt428_tax_line_52")
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-yt/yt428_tax_on_taxable_income_line_8", D("1522.43")),
        ("ca-yt/yt428_tax_on_split_income_line_51", D("0")),
    ]
    assert line.total == D("1522.43")


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/sum",
                "reference": "52",
                "unit": "ca/cad",
                "params": {"rounding": "ca-yt/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-yt/yt428_tax_on_taxable_income_line_8",
                        "ca-yt/yt428_tax_on_split_income_line_51",
                    ]
                },
                "blank": {"ca-yt/yt428_tax_on_split_income_line_51": "0"},
                "produces": {"output": "ca-yt/yt428_tax_line_52"},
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
