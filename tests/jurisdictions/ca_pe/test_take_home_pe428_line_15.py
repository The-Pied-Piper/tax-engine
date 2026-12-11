"""PE428 (2025) line 15, the eligible dependant's net income.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 15: Your eligible dependant's net income from line
23600 of their return". It is the figure Schedule 5 line 30400 line 4 asks for, so line 15 reads
Schedule 5's export (`ca/schedule_5.eligible_dependant_net_income_line_4`) and never asks again. It
is signed, and a request that gives no figure leaves it blank.

The manifest part is loaded from the package, beside the real Schedule 5 and the T1 forms it reads.
The header and the form's export are made up here, because the shared scaffold owns them.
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
PART_NAME = "pe428_line_15.yaml"
IDENTIFIER = "ca-pe/pe428_eligible_dependant_net_income_line_15"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
PARTS = (*FEDERAL_PARTS, *form_part_names("schedule_5"), PART_NAME)


def line_12(take_home_service: TakeHomeService, dependant: str | None) -> Decimal | None:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    sheet = compute(service, "70000", None if dependant is None else {DEPENDANT: dependant})
    artifact = sheet.get(prince_edward_island_kinds().kind(IDENTIFIER))
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize("dependant", ["0", "20000.50", "-500"])
def test_line_12_is_the_dependant_net_income_schedule_5_holds(
    take_home_service: TakeHomeService, dependant: str
) -> None:
    assert line_12(take_home_service, dependant) == D(dependant)


def test_line_12_is_blank_when_no_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    assert line_12(take_home_service, None) is None


def test_the_part_is_one_untitled_unnumbered_record_total_that_passes_the_blank_on() -> None:
    part: Any = yaml.safe_load((PE_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_5.eligible_dependant_net_income_line_4"},
            "blank": {"records": {DEPENDANT: "pass_on"}},
            "produces": {"output": IDENTIFIER},
        }
    ]
