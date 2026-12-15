"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 95, the spouse's months premium, as
the Quebec take-home manifest wires it. The line's wording is to be confirmed; the ticket's build
plan gives it as the box 74 row times $62.00 plus the box 75 row times $63.83, the two rows of
line 88 for the spouse's boxes.

The line is five parts: the printed monthly amounts as two `core/credit_amount` steps (the
`ca-qc/schedule_k_monthly_amount_box_74` and `_box_75` datasets, 62.00 and 63.83), the two rows as
`core/multiply` (the months of the box times the monthly amount, rounded half-up to the cent), and
`core/sum` of the rows. This module holds the shape of each part and the figures of the rows and of
the line, so that no part needs a module of its own. The spouse's boxes 74 and 75 are given
straight to the form. The expected figures are hand-computed, not an official example.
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

LINE = "ca-qc/schedule_k_spouse_months_premium_line_95"
ROW_74 = "ca-qc/schedule_k_amount_for_months_box_74"
ROW_75 = "ca-qc/schedule_k_amount_for_months_box_75"
PARTS = PART_D[14:19]
PART_SHAPES: dict[str, list[dict[str, Any]]] = {
    "tp1_schedule_k_line_95_box_74_amount.yaml": [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca-qc/schedule_k_monthly_amount_box_74"},
            "produces": {"output": "ca-qc/schedule_k_monthly_amount_box_74"},
        }
    ],
    "tp1_schedule_k_line_95_box_74.yaml": [
        {
            "name": "core/multiply",
            "title": "Premium for the months from January to June, spouse",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "multiplicand": "ca-qc/schedule_k_spouse_months_january_to_june_box_74",
                "multiplier": "ca-qc/schedule_k_monthly_amount_box_74",
            },
            "produces": {"output": ROW_74},
        }
    ],
    "tp1_schedule_k_line_95_box_75_amount.yaml": [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": "ca-qc/schedule_k_monthly_amount_box_75"},
            "produces": {"output": "ca-qc/schedule_k_monthly_amount_box_75"},
        }
    ],
    "tp1_schedule_k_line_95_box_75.yaml": [
        {
            "name": "core/multiply",
            "title": "Premium for the months from July to December, spouse",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "multiplicand": "ca-qc/schedule_k_spouse_months_july_to_december_box_75",
                "multiplier": "ca-qc/schedule_k_monthly_amount_box_75",
            },
            "produces": {"output": ROW_75},
        }
    ],
    "tp1_schedule_k_line_95.yaml": [
        {
            "name": "core/sum",
            "reference": "95",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {"parts": [ROW_74, ROW_75]},
            "produces": {"output": LINE},
        }
    ],
}


@pytest.mark.parametrize("key", list(SPOUSE_COLUMNS))
def test_the_rows_and_line_95_for_the_spouse_months_given_to_part_c(
    take_home_service: TakeHomeService, key: tuple[str, str, str]
) -> None:
    sheet = spouse_part_d(take_home_service, key, PARTS)

    assert str(sheet.get(quebec_kinds().kind(ROW_74)).value) == SPOUSE_COLUMNS[key][2]
    assert str(sheet.get(quebec_kinds().kind(ROW_75)).value) == SPOUSE_COLUMNS[key][3]
    assert (
        str(sheet.get(quebec_kinds().kind(LINE)).value) == SPOUSE_COLUMNS[key][SPOUSE_INDEX["95"]]
    )


@pytest.mark.parametrize("file", list(PART_SHAPES))
def test_each_part_is_as_printed(file: str) -> None:
    part = yaml.safe_load((QUEBEC_PARTS / file).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == PART_SHAPES[file]


@pytest.mark.parametrize(
    "identifier",
    [
        "ca-qc/schedule_k_monthly_amount_box_74",
        "ca-qc/schedule_k_monthly_amount_box_75",
        ROW_74,
        ROW_75,
        LINE,
    ],
)
def test_the_kinds_are_registered_non_negative_decimal_amounts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
