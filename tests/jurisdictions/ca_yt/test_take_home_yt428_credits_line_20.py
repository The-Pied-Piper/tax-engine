"""YT428 (2025) line 17, amount from line 31217 of your return, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 20 and line 58305: Amount from line 31217 of your
return". The line is a copy, so its one step is a core/record_total over the export that gives it
(ca/t1_lines_copied_by_provinces.ei_premiums_on_self_employment_line_31217), as Newfoundland and
Labrador's line it mirrors is.

The test builds the engine over the real federal parts and the real `yt428_credits_line_20.yaml`
through the shared `take_home_service` fixture, and types in only the salary (and, for the line
copied from an optional T1 input, the amount). The header and the form declaration are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_EI_PREMIUMS_ON_SELF_EMPLOYMENT_LINE_20
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_ei_premiums_on_self_employment_line_20"
PART_NAME = "yt428_credits_line_20.yaml"

PARTS = (*FEDERAL_PARTS, PART_NAME)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00"), ("200000", "0.00")],
)
def test_line_20_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_20_is_the_t1_line_31217_amount_when_the_filer_has_one(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/ei_premiums_on_self_employment": "10.01"})

    assert value(sheet, IDENTIFIER) == D("10.01")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    return part


def test_the_part_is_one_record_total_step_over_the_export() -> None:
    (step,) = _part()["capabilities"]

    assert step == {
        "name": "core/record_total",
        "title": "Amount from line 31217 of your return",
        "reference": "20",
        "unit": "ca/cad",
        "consumes": {
            "records": "ca/t1_lines_copied_by_provinces.ei_premiums_on_self_employment_line_31217"
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_EI_PREMIUMS_ON_SELF_EMPLOYMENT_LINE_20
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
