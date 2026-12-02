"""The Nunavut form `ca-nu/nu428` (Form NU428, CRA 5014-C): its name, its title as printed, and its
exports: line 8, the Nunavut tax on taxable income, and line 66, the Nunavut tax, which the form
supplies as `ca/provincial_tax.amount` for T1 line 42800 (line 53 is a copy of line 8 and has no
step, and the lines after it read line 8 directly).

The part file names the form and its exports; line parts carry the capabilities. The part is read as
YAML and composed here with the real line parts, and the kinds come from the Nunavut package list in
`support.py`."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nu import nu428_support as s
from tests.jurisdictions.ca_nu.conftest import TakeHomeService
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.jurisdictions.ca_nu.tax_support import CHAIN_66, HEADER, compute, value
from tests.kinds import non_negative

D = Decimal
PART = s.NU_PARTS / "nu428.yaml"
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"
EXPORTS = ["ca-nu/nu428_bracket_rate_line_5", s.LINE_8, LINE_66]


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == s.FORM_NAME
    assert form["title"] == "Form NU428: Nunavut Tax"
    assert form["required"] is True


def test_the_form_exports_line_8_and_line_66() -> None:
    assert _part()["form"]["exports"] == EXPORTS


def test_the_form_supplies_line_66_as_the_provincial_tax_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["supplies"] == {"ca/provincial_tax.amount": LINE_66}
    assert list(part["form"]) == ["name", "title", "required", "exports", "supplies"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


@pytest.mark.parametrize("identifier", EXPORTS)
def test_each_export_is_a_registered_non_negative_amount_kind(identifier: str) -> None:
    kinds = nunavut_kinds()

    assert identifier in kinds.identifiers()
    kind = kinds.kind(identifier)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


@pytest.mark.parametrize(
    ("salary", "line_8", "line_66"),
    [
        ("20000", "793.40", "0.00"),
        ("30000", "1189.40", "346.29"),
        ("70000", "3212.24", "2266.51"),
        ("200000", "14600.00", "13651.70"),
    ],
)
def test_the_real_form_part_and_line_parts_compose_to_lines_8_and_66(
    take_home_service: TakeHomeService, salary: str, line_8: str, line_66: str
) -> None:
    service = take_home_service(HEADER, PART.read_text(encoding="utf-8"), *CHAIN_66)
    sheet = compute(service, salary)

    assert value(sheet, s.LINE_8) == D(line_8)
    assert value(sheet, LINE_66) == D(line_66)
