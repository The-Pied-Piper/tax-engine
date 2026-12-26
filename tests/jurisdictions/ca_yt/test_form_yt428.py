"""The Yukon form `ca-yt/yt428` (Form YT428, CRA 5011-C): its name, its title as printed, and its
exports: line 5, the bracket rate the return summary's marginal rate reads, line 8, the Yukon tax
on taxable income, and line 79, the Yukon tax, which the form supplies as
`ca/provincial_tax.amount` for T1 line 42800 (line 50 is a copy of line 8 and has no step, and the
lines after it read line 8 directly).

The part file names the form and its exports; line parts carry the capabilities. The part is read as
YAML and composed here with the real line parts, and the kinds come from the Yukon
package list in `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_yt import yt428_support as s
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import S2
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.jurisdictions.ca_yt.tax_support import CHAIN_79, HEADER, compute, value
from tests.kinds import non_negative

D = Decimal
PART = s.YT_PARTS / "yt428.yaml"
LINE_79 = "ca-yt/yt428_yukon_tax_line_79"
LINE_5 = "ca-yt/yt428_bracket_rate_line_5"
EXPORTS = [LINE_5, s.LINE_8, LINE_79]


def _part() -> dict[str, Any]:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_form_is_named_titled_as_printed_and_required() -> None:
    form = _part()["form"]

    assert form["name"] == s.FORM_NAME
    assert form["title"] == "Form YT428: Yukon Tax"
    assert form["required"] is True


def test_the_form_exports_lines_5_8_and_79() -> None:
    assert _part()["form"]["exports"] == EXPORTS


def test_the_form_supplies_line_79_as_the_provincial_tax_and_declares_no_capabilities() -> None:
    part = _part()

    assert part["form"]["supplies"] == {"ca/provincial_tax.amount": LINE_79}
    assert list(part["form"]) == ["name", "title", "required", "exports", "supplies"]
    assert list(part) == ["form", "capabilities"]
    assert part["capabilities"] == []


@pytest.mark.parametrize("identifier", EXPORTS)
def test_each_export_is_a_registered_non_negative_amount_kind(identifier: str) -> None:
    kinds = yukon_kinds()

    assert identifier in kinds.identifiers()
    kind = kinds.kind(identifier)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


@pytest.mark.parametrize(
    ("salary", "line_8", "line_79"),
    [
        ("20000", "1015.55", "0.00"),
        ("30000", "1522.43", "280.59"),
        ("70000", "4025.70", "2619.67"),
        ("200000", "17382.93", "16001.15"),
    ],
)
def test_the_real_form_part_and_line_parts_compose_to_lines_8_and_79(
    take_home_service: TakeHomeService, salary: str, line_8: str, line_79: str
) -> None:
    service = take_home_service(
        HEADER, PART.read_text(encoding="utf-8"), *CHAIN_79, other_forms=(S2,)
    )
    sheet = compute(service, salary)

    assert value(sheet, s.LINE_8) == D(line_8)
    assert value(sheet, LINE_79) == D(line_79)
