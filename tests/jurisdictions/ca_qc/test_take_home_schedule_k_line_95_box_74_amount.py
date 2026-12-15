"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 95, the printed 62.00 of the box 74
row, as the Quebec take-home manifest wires it, for the spouse's box 74. Printed as "Number of
months entered in box 74 x $62.00".

`core/credit_amount` takes the printed 62.00 from the `ca-qc/schedule_k_monthly_amount_box_74`
dataset, claimed whole; it is not a line of the form.
"""

from __future__ import annotations

import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_monthly_amount_box_74"
FILE = "tp1_schedule_k_line_95_box_74_amount.yaml"


def test_the_part_is_as_printed() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "core/credit_amount",
            "unit": "ca/cad",
            "params": {"amount": LINE},
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = quebec_kinds().kind(LINE)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
