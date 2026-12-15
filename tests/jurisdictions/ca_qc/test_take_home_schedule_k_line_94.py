"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 94, the spouse's maximum premium, as
the Quebec take-home manifest wires it. The line's wording is to be confirmed; the ticket's build
plan gives it as the printed maximum 755, the figure line 87 prints.

`core/credit_amount` takes the printed 755.00 from the `ca-qc/schedule_k_line_94_maximum` dataset
(its own family, as line 87 has), claimed whole. It reads no input, so one figure is checked.
"""

from __future__ import annotations

import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import PART_D, spouse_part_d
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_spouse_maximum_premium_line_94"
PARTS = PART_D[13:14]
FILE = "tp1_schedule_k_line_94.yaml"


def test_line_94_is_the_printed_755(take_home_service: TakeHomeService) -> None:
    sheet = spouse_part_d(take_home_service, ("766.00", "6", "6"), PARTS)

    assert str(sheet.get(quebec_kinds().kind(LINE)).value) == "755.00"


def test_the_part_is_as_printed() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "reference": "94",
            "unit": "ca/cad",
            "params": {"amount": "ca-qc/schedule_k_line_94_maximum"},
            "produces": {"output": LINE},
        }
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(LINE)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
