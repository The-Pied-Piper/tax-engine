"""The Schedule B Part C line 36 input (2025), as the Quebec take-home manifest part declares it.

Revenu Quebec TP-1.D.B-V (2025-12), Schedule B, Part C (page 2), line 36: "Medical expenses (see
line 381 in the guide)". The guide (TP-1.G-V, 2025-12, page 50, line 381) says: "you can enter any
part of your or your spouse's medical expenses that is more than 3% of your income (line 275)", and
lists the premium payable under the Quebec prescription drug insurance plan among the eligible
expenses. The engine adds that premium itself (Schedule K), so this optional input is the filer's
other medical expenses and EXCLUDES the premium; a request that leaves it out is read as blank, and
line 36 reads the blank as 0.
"""

from __future__ import annotations

from typing import Any

import yaml

from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS
from tests.jurisdictions.ca_qc.schedule_b_part_c_support import FORM, LINE_36_INPUT, LINE_36_TYPED
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PRINTED = "Medical expenses (see line 381 in the guide)"


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / LINE_36_INPUT).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_declares_only_the_optional_line_36_input_with_the_printed_words() -> None:
    part = _part()

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    (declaration,) = part["inputs"]
    assert declaration == {
        "name": LINE_36_TYPED,
        "title": PRINTED,
        "reference": "36",
        "unit": "ca/cad",
        "required": False,
        "default": None,
        "basis": PRINTED,
    }


def test_the_amount_is_a_registered_non_negative_amount() -> None:
    kind = quebec_kinds().kind(LINE_36_TYPED)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
