"""PE428 (2025) line 16, the amount for an eligible dependant.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 16 and line 58160: Line 14 minus line 15 (if
negative, enter "0") (maximum $12,443) =". Built as ON428 line 16 is: the printed maximum from its
dataset, line 14 less line 15 not below 0, then the lesser of the two. A blank line 15 (no dependant
net income) is no claim, so line 16 is blank, and line 19 reads it as 0.

Hand-computed. Net income 0 gives 13,687.00 less 0, held to the maximum 12,443.00; 1,244.00 gives
12,443.00; 5,000.00 gives 8,687.00; 13,687.00 and more gives 0.00; a loss of 500.00 gives
14,187.00, held to 12,443.00.

The manifest parts are loaded from the package, beside the real Schedule 5 and the T1 forms it
reads. The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import FEDERAL_PARTS, HEADER, compute, form
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
LINE_PART_NAME = "pe428_line_16.yaml"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
BASE = "ca-pe/eligible_dependant_amount_base"
LINE_15 = "ca-pe/pe428_eligible_dependant_net_income_line_15"
MAXIMUM = "ca-pe/pe428_eligible_dependant_amount_maximum"
BEFORE_MAXIMUM = "ca-pe/pe428_eligible_dependant_amount_before_maximum_line_16"
LINE = "ca-pe/pe428_eligible_dependant_amount_line_16"
PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_5"),
    "pe428_line_14.yaml",
    "pe428_line_15.yaml",
    LINE_PART_NAME,
)


def line_16(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    service = take_home_service(HEADER, form(LINE), *PARTS)
    sheet = compute(service, "70000", None if dependant is None else {DEPENDANT: dependant})
    artifact = sheet.get(prince_edward_island_kinds().kind(LINE))
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("dependant", "amount"),
    [
        ("0", "12443.00"),
        ("1244", "12443.00"),
        ("5000", "8687.00"),
        ("13687", "0.00"),
        ("20000", "0.00"),
        ("-500", "12443.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_held_to_the_printed_maximum(
    take_home_service: TakeHomeService, dependant: str, amount: str
) -> None:
    assert line_16(take_home_service, dependant) == D(amount)


def test_line_16_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_16(take_home_service, None) is None


def test_the_part_is_the_maximum_then_line_14_less_line_15_then_the_lesser_of_the_two() -> None:
    part: Any = yaml.safe_load((PE_PARTS / LINE_PART_NAME).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca-pe/eligible_dependant_amount_maximum"},
            "produces": {"output": MAXIMUM},
        },
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"parts": [LINE_15]},
            "blank": {LINE_15: "pass_on"},
            "produces": {"output": LINE_15 + "_not_below_zero"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": BASE, "less": LINE_15 + "_not_below_zero"},
            "blank": {"less": "pass_on"},
            "produces": {"output": BEFORE_MAXIMUM},
        },
        {
            "name": "core/lesser_of",
            "title": "Amount for an eligible dependant",
            "reference": "16",
            "unit": "ca/cad",
            "consumes": {"amounts": [BEFORE_MAXIMUM, MAXIMUM]},
            "blank": {"amounts": "pass_on"},
            "produces": {"output": LINE},
        },
    ]
