"""YT428 (2025) line 51's input, which a salary-only caller does not give.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 51 and line 61510: Yukon tax on split income
(complete Form T1206)". Form T1206 is not built, so the line is one optional input, left blank by
a salary-only caller and read as 0 by line 52. Line 52 at $20,000 is 1,015.55 with the line left
out and 1,115.65 with a line 51 of 100.10. The declaration is read from the real part."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_TAX_ON_SPLIT_INCOME_LINE_51
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_52, HEADER, compute, form, value
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
PART_NAME = "yt428_line_51_input.yaml"
OUTPUTS = ["ca-yt/yt428_tax_line_52"]
CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    ("20000", {}, {"ca-yt/yt428_tax_line_52": "1015.55"}),
    (
        "20000",
        {"ca-yt/yt428_tax_on_split_income_line_51": "100.10"},
        {"ca-yt/yt428_tax_line_52": "1115.65"},
    ),
]
KINDS: list[tuple[str, AmountKind]] = [
    ("ca-yt/yt428_tax_on_split_income_line_51", YT428_TAX_ON_SPLIT_INCOME_LINE_51),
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


def test_the_part_is_what_the_form_prints() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-yt/yt428"},
        "inputs": [
            {
                "name": "ca-yt/yt428_tax_on_split_income_line_51",
                "title": "Yukon tax on split income (complete Form T1206)",
                "reference": "51",
                "unit": "ca/cad",
                "required": False,
                "default": None,
                "basis": "Line 51 and line 61510: Yukon tax on split income (complete Form T1206)",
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
