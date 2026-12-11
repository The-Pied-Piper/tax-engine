"""PE428 (2025) line 14, the base of the amount for an eligible dependant.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 14: Base amount 13,687.00". The figure is the
`ca-pe/eligible_dependant_amount_base` dataset, claimed whole through core/credit_amount, so it is
the same at every salary.

The manifest part is loaded from the package. The header and the form's export are made up here,
because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_pe
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import HEADER, SALARY_PARTS, compute, form, value

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
PART_NAME = "pe428_line_14.yaml"
IDENTIFIER = "ca-pe/eligible_dependant_amount_base"


def test_line_11_is_the_printed_base(take_home_service: TakeHomeService) -> None:
    service = take_home_service(HEADER, form(IDENTIFIER), *SALARY_PARTS, PART_NAME)

    assert value(compute(service, "20000"), IDENTIFIER) == D("13687.00")


def test_the_part_is_one_credit_amount_step_titled_base_amount_with_reference_11() -> None:
    part: Any = yaml.safe_load((PE_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "title": "Base amount",
            "reference": "14",
            "unit": "ca/cad",
            "params": {"amount": IDENTIFIER},
            "produces": {"output": IDENTIFIER},
        }
    ]
