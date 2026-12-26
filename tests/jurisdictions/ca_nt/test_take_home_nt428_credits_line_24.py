"""NT428 (2025) line 24, line 18 plus line 23, and line 25, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 24: Line 18 plus line 23" and "Line 25: Amount
from line 24 of the previous page". Line 24 is one core/sum over line 18 (the personal amounts)
and line 23 (the CPP and EI amounts). Line 25 is a copy of line 24 and has no step of its own: the
line that reads it reads line 24 directly, as Nunavut's line 25 does.

The test builds the engine over the real federal parts and the real parts of lines 9 to 24 through
the shared `take_home_service` fixture, and types in only the salary (and, in some tests, an
optional line or a year of birth). Figures hand-computed from the printed forms (not a CRA
example): line 18 is 17,842.00, line 23 is 1,144.75 / 1,803.75 / 4,369.23, so line 24 (and line 25)
is 18,986.75 at $20,000, 19,645.75 at $30,000 and 22,211.23 at $70,000. Born 1950 (no CPP on the age
side, line 10 from the age worksheet): 26,897.00 / 27,061.00 / 23,974.78.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_nt.catalog import NT428_CREDITS_SUBTOTAL_LINE_24
from tests.jurisdictions.ca_nt.conftest import TakeHomeService
from tests.jurisdictions.ca_nt.credits_support import FEDERAL_PARTS, HEADER, compute, form, value
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-nt/nt428_credits_subtotal_line_24"
PART_NAME = "nt428_credits_line_24.yaml"

LINES = ["ca-nt/nt428_credits_subtotal_line_18", "ca-nt/nt428_cpp_ei_and_other_line_23"]
PARTS = (
    *FEDERAL_PARTS,
    "nt428_credits_line_9.yaml",
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
    "nt428_credits_line_11.yaml",
    "nt428_credits_line_12.yaml",
    "nt428_credits_line_13.yaml",
    "nt428_credits_line_14.yaml",
    "nt428_credits_line_15.yaml",
    "nt428_credits_line_16.yaml",
    "nt428_credits_line_16_claim_check.yaml",
    "nt428_credits_line_17_input.yaml",
    "nt428_credits_line_18.yaml",
    "nt428_credits_line_19.yaml",
    "nt428_credits_line_20.yaml",
    "nt428_credits_line_21.yaml",
    "nt428_credits_line_22.yaml",
    "nt428_credits_line_23.yaml",
    PART_NAME,
)


def _sheet(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str] | None = None,
    birth_year: int | None = None,
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given, birth_year)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "18986.75"), ("30000", "19645.75"), ("70000", "22211.23"), ("200000", "22275.58")],
)
def test_line_24_is_line_18_plus_line_23(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D(expected)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "26897.00"), ("30000", "27061.00"), ("70000", "23974.78")],
)
def test_line_24_for_a_filer_born_in_1950(
    take_home_service: TakeHomeService, salary: str, expected: str
) -> None:
    assert value(_sheet(take_home_service, salary, birth_year=1950), IDENTIFIER) == D(expected)


def test_line_24_adds_an_optional_personal_amount_and_a_self_employment_amount(
    take_home_service: TakeHomeService,
) -> None:
    given = {
        "ca/spouse_net_income_line_4": "16842.00",
        "ca/spouse_or_common_law_partner_on_december_31": "1",
        "ca/self_employment_cpp_qpp_contributions": "100.25",
    }
    sheet = _sheet(take_home_service, "20000", given)

    assert value(sheet, LINES[0]) == D("18842.00")
    assert value(sheet, LINES[1]) == D("1245.00")
    assert value(sheet, IDENTIFIER) == D("20087.00")


def test_the_trace_is_one_sum_of_lines_18_and_23(take_home_service: TakeHomeService) -> None:
    sheet = _sheet(take_home_service, "20000")
    kinds = northwest_territories_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("17842.00")),
        (LINES[1], D("1144.75")),
    ]
    assert line.total == D("18986.75")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((NT_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nt/nt428_credits"}
    return part


def test_the_part_is_one_untitled_sum_step_over_lines_18_and_23_with_nothing_blank() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "24",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nt/cent_rounding"},
        "consumes": {"parts": LINES},
        "produces": {"output": IDENTIFIER},
    }


def test_line_25_has_no_step_of_its_own() -> None:
    (step,) = _part()["capabilities"]

    assert step["reference"] == "24"
    assert not (NT_PARTS / "nt428_credits_line_25.yaml").exists()


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_CREDITS_SUBTOTAL_LINE_24
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
