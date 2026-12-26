"""YT428 (2025) line 65, line 63 plus line 64, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 65: Line 63 plus line 64 =". Lines 63 (the
Certificate YBITC-1 amount) and 64 (the unused credit from the last notice of assessment) are
optional inputs a salary-only filer leaves blank, each read as 0, so the line is 0.00. The line does
not depend on the salary. The form prints no title for the line.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_BUSINESS_INVESTMENT_TAX_CREDIT_TOTAL_LINE_65,
)
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_65, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_65.yaml"
PARTS = CHAIN_65
OUTPUT = "ca-yt/yt428_business_investment_tax_credit_total_line_65"
L63 = "ca-yt/yt428_business_investment_tax_credit_line_63"
L64 = "ca-yt/yt428_unused_business_investment_tax_credit_line_64"
CASES: list[tuple[str, dict[str, str], str]] = [
    ("30000", {}, "0.00"),
    ("30000", {L63: "100.00"}, "100.00"),
    ("30000", {L64: "50.25"}, "50.25"),
    ("70000", {L63: "100.00", L64: "50.25"}, "150.25"),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(
        HEADER, form(OUTPUT, "ca-yt/yt428_tax_line_62"), *PARTS, other_forms=(S2,)
    )
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figures(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str],
    expected: str,
) -> None:
    assert value(_sheet(take_home_service, salary, given), OUTPUT) == D(expected)


def test_the_trace_is_one_sum_with_the_blank_parts_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "30000")
    kinds = yukon_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (L63, D("0")),
        (L64, D("0")),
    ]
    assert line.total == D("0.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428"}
    return part


def test_the_part_is_the_step_the_form_prints() -> None:
    assert _part()["capabilities"] == [
        {
            "name": "core/sum",
            "reference": "65",
            "unit": "ca/cad",
            "params": {"rounding": "ca-yt/cent_rounding"},
            "consumes": {"parts": [L63, L64]},
            "blank": {L63: "0", L64: "0"},
            "produces": {"output": OUTPUT},
        }
    ]


def test_the_kind_is_a_registered_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(OUTPUT)

    assert kind is YT428_BUSINESS_INVESTMENT_TAX_CREDIT_TOTAL_LINE_65
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
