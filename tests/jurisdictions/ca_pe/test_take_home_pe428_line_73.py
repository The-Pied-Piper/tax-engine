"""PE428 (2025) line 73, the amounts from line 72 of columns 1 and 2, added, real parts.

Form text (Form PE428, CRA 5002-C, confirmed 2026-12-15 from the text version): Line 73: Add the
amounts from line 72 of columns 1 and 2. Enter this amount on line 82 of the next page. Adjusted
family income

One core/sum. Column 2 is the partner's, 0 when no partner is given, so a filer with no partner has
line 73 equal to line 72 of column 1: 19,835.00 at $20,000. Hand figures at $20,000 with a partner
net income of 8,000.00 and a partner UCCB income of 300.00: column 2 is 7,700.00, so line 73 is
19,835.00 + 7,700.00 = 27,535.00.

The test builds the engine over the real federal parts and the real parts of lines 1 to 73 through
the shared `take_home_service` fixture.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca_pe.catalog import PE428_ADJUSTED_FAMILY_INCOME_LINE_73
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import (
    CHAIN_73,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
PART_NAME = "pe428_line_73.yaml"
OUTPUT = "ca-pe/pe428_adjusted_family_income_line_73"
PARTNER = {
    "ca/spouse_net_income_line_4": "8000",
    "ca/spouse_or_common_law_partner_on_december_31": "1",
}
EXPORTS = (
    "ca-pe/pe428_tax_line_67",
    "ca-pe/pe428_net_income_line_68",
    "ca-pe/pe428_uccb_repayment_line_69",
    "ca-pe/pe428_adjusted_family_income_line_72",
    "ca-pe/pe428_spouse_adjusted_family_income_line_72",
    "ca-pe/pe428_adjusted_family_income_line_73",
)
CASES: list[tuple[str, dict[str, str], str]] = [
    ("20000", {}, "19835.00"),
    ("30000", {}, "29735.00"),
    ("70000", {}, "69335.00"),
    ("20000", PARTNER, "27835.00"),
    ("20000", {**PARTNER, "ca-pe/pe428_uccb_income_line_71_column_2": "300.00"}, "27535.00"),
]


def _sheet(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str] | None = None
) -> Any:
    service = take_home_service(HEADER, form(*EXPORTS), *CHAIN_73)
    return compute(service, salary, given)


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_the_line_figure(
    take_home_service: TakeHomeService, salary: str, given: dict[str, str], expected: str
) -> None:
    assert value(_sheet(take_home_service, salary, given), OUTPUT) == D(expected)


def test_the_trace_is_one_sum_of_line_72_of_both_columns_in_order(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", PARTNER)
    kinds = prince_edward_island_kinds()

    (line,) = [t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(OUTPUT)]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        ("ca-pe/pe428_adjusted_family_income_line_72", D("19835.00")),
        ("ca-pe/pe428_spouse_adjusted_family_income_line_72", D("8000.00")),
    ]
    assert line.total == D("27835.00")


def test_the_part_is_the_one_titled_sum_the_form_prints() -> None:
    part = yaml.safe_load((PE_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-pe/pe428"},
        "capabilities": [
            {
                "name": "core/sum",
                "title": "Adjusted family income",
                "reference": "73",
                "unit": "ca/cad",
                "params": {"rounding": "ca-pe/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-pe/pe428_adjusted_family_income_line_72",
                        "ca-pe/pe428_spouse_adjusted_family_income_line_72",
                    ]
                },
                "produces": {"output": OUTPUT},
            }
        ],
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(OUTPUT)

    assert kind is PE428_ADJUSTED_FAMILY_INCOME_LINE_73
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
