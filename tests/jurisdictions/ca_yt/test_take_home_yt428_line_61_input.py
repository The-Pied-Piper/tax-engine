"""YT428 (2025) line 61's input, which a salary-only caller does not give.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 61: Territorial foreign tax credit (complete
Form T2036)". Form T2036 is not built, so the line is one optional input, left blank by a salary-
only caller and read as 0 by line 62. Line 62 at $30,000 is 280.59 with the line left out and
180.59 with a line 61 of 100.00."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TERRITORIAL_FOREIGN_TAX_CREDIT_LINE_61
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_62, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_61_input.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_62"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("30000", {}, {"ca-yt/yt428_tax_line_62": "280.59"}),
    (
        "30000",
        {"ca-yt/yt428_territorial_foreign_tax_credit_line_61": "100.00"},
        {"ca-yt/yt428_tax_line_62": "180.59"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    (
        "ca-yt/yt428_territorial_foreign_tax_credit_line_61",
        YT428_TERRITORIAL_FOREIGN_TAX_CREDIT_LINE_61,
    ),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*OUTPUTS), *CHAIN_62)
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
        "inputs": [
            {
                "name": "ca-yt/yt428_territorial_foreign_tax_credit_line_61",
                "title": "Territorial foreign tax credit (complete Form T2036)",
                "reference": "61",
                "unit": "ca/cad",
                "required": False,
                "default": None,
                "basis": "Line 61: Territorial foreign tax credit (complete Form T2036)",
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
