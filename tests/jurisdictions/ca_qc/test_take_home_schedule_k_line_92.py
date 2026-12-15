"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 92, the spouse's premium, as the
Quebec take-home manifest wires it. Printed (to be confirmed) as line 91 times box 76 over 12.

Form text: the ticket confirms only "If you wish to pay your spouse's premium, complete lines 91
through 97" (Part C) and "+ 97" on line 97; the wording of lines 92 to 96 is to be confirmed, so
this module pins the steps and the hand-computed figures, not a quote. Line 91 is a copy of line 83
(as line 84 is), so line 83 is read directly. `core/apply_ratio` multiplies line 83 by box 76 and
divides by the printed 12 (the `ca-qc/schedule_k_months_in_year_line_85` dataset, as line 85 does)
as one exact fraction, rounded once half-up to the cent by `ca-qc/cent_rounding`.
Line 83 and the spouse's boxes 74 and 75 are given straight to the form, so a test can pick the
months. The expected figures are hand-computed, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import (
    PART_D,
    SPOUSE_COLUMNS,
    SPOUSE_INDEX,
    spouse_part_d,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_spouse_premium_for_months_line_92"
PARTS = (PART_D[0], PART_D[11])
FILE = "tp1_schedule_k_line_92.yaml"
STEPS: list[dict[str, Any]] = [
    {
        "name": "core/apply_ratio",
        "reference": "92",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "amount": "ca-qc/schedule_k_column_premium_line_83",
            "numerator": "ca-qc/schedule_k_spouse_months_total_box_76",
            "denominator": "ca-qc/schedule_k_months_in_year_line_85",
        },
        "produces": {"output": LINE},
    }
]


@pytest.mark.parametrize("key", list(SPOUSE_COLUMNS))
def test_line_92_for_a_line_83_and_the_spouse_months_given_to_part_c(
    take_home_service: TakeHomeService, key: tuple[str, str, str]
) -> None:
    sheet = spouse_part_d(take_home_service, key, PARTS)

    assert (
        str(sheet.get(quebec_kinds().kind(LINE)).value) == SPOUSE_COLUMNS[key][SPOUSE_INDEX["92"]]
    )


def test_the_part_is_as_printed() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == STEPS


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(LINE)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
