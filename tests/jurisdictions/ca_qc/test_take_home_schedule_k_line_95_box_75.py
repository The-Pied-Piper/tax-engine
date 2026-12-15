"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 95, the box 75 row, as the Quebec
take-home manifest wires it. Printed as "Number of months entered in box 75 x $63.83" for the
spouse.

`core/credit_amount` takes the printed 63.83 from the `ca-qc/schedule_k_monthly_amount_box_75`
dataset and `core/multiply` multiplies the months of box 75 by it, rounded half-up to the cent by
`ca-qc/cent_rounding`. The spouse's boxes 74 and 75 are given straight to the form. The expected
figures are hand-computed, not an official example.
"""

from __future__ import annotations

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import (
    PART_D,
    SPOUSE_COLUMNS,
    spouse_part_d,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_amount_for_months_box_75"
PARTS = PART_D[16:18]
FILE = "tp1_schedule_k_line_95_box_75.yaml"


@pytest.mark.parametrize("key", list(SPOUSE_COLUMNS))
def test_the_box_75_row_for_the_spouse_months_given_to_part_c(
    take_home_service: TakeHomeService, key: tuple[str, str, str]
) -> None:
    sheet = spouse_part_d(take_home_service, key, PARTS)

    assert str(sheet.get(quebec_kinds().kind(LINE)).value) == SPOUSE_COLUMNS[key][3]


def test_the_part_is_as_printed() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "core/multiply",
            "title": "Premium for the months from July to December, spouse",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "multiplicand": "ca-qc/schedule_k_spouse_months_july_to_december_box_75",
                "multiplier": "ca-qc/schedule_k_monthly_amount_box_75",
            },
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(LINE)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
