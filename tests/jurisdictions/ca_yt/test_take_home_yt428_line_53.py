"""YT428 (2025) line 53, the Yukon non-refundable tax credits from line 49, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 53: Yukon non-refundable tax credits from line
49". Line 53 is a copy of line 49 on the credits form, so the one step reads that form's line 49
export: 1,199.66 at $20,000, 1,241.84 at $30,000 and 1,406.03 at $70,000."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_NON_REFUNDABLE_CREDITS_LINE_53
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_53, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_53.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_52", "ca-yt/yt428_non_refundable_credits_line_53"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_non_refundable_credits_line_53": "1199.66"}),
    ("30000", {}, {"ca-yt/yt428_non_refundable_credits_line_53": "1241.84"}),
    ("70000", {}, {"ca-yt/yt428_non_refundable_credits_line_53": "1406.03"}),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_non_refundable_credits_line_53", YT428_NON_REFUNDABLE_CREDITS_LINE_53),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_53)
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


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Yukon non-refundable tax credits from line 49",
                "reference": "53",
                "unit": "ca/cad",
                "consumes": {"records": "ca-yt/yt428_credits.yt428_non_refundable_credits_line_49"},
                "produces": {"output": "ca-yt/yt428_non_refundable_credits_line_53"},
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
