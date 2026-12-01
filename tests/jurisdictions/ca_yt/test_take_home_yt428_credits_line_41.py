"""YT428 (2025) line 41, from the salary alone, real parts.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 41 and line 58729: Allowable amount of medical
expenses for other dependants (amount from line 33199 of your return)". The line is a copy, so its
one step is a core/record_total over the export that gives it
(ca/t1_lines_copied_by_provinces.other_dependants_medical_expenses_line_33199), as Newfoundland
and Labrador's line it mirrors is.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import YT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_41
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_other_dependants_medical_expenses_line_41"
PART_NAME = "yt428_credits_line_41.yaml"

PARTS = (
    *FEDERAL_PARTS,
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("30000", "0.00"), ("70000", "0.00")],
)
def test_line_41_at_a_salary(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


def test_line_41_is_the_t1_line_33199_amount_when_the_filer_has_one(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {"ca/other_dependants_medical_expenses": "321.09"})

    assert value(sheet, IDENTIFIER) == D("321.09")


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
        "title": (
            "Allowable amount of medical expenses for other dependants "
            "(amount from line 33199 of your return)"
        ),
        "reference": "41",
        "unit": "ca/cad",
        "consumes": {
            "records": (
                "ca/t1_lines_copied_by_provinces" + ".other_dependants_medical_expenses_line_33199"
            )
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_41
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
