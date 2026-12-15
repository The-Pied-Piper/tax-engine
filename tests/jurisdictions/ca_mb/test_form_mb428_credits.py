"""The Manitoba form MB428 in two parts of the same title, `ca-mb/mb428_credits` (lines 1 to 40) and
`ca-mb/mb428_credits_part_2` (lines 41 to 57), and the kinds they export. The first part exports
line 5, the rate of the column line 1 is in (the return summary reads it for the marginal tax
rate), line 8, Manitoba tax on taxable income, the age amount worksheet's line 4 and the age amount
claimed on line 10 before the maximum check (the return summary reads both for the fall of the age
amount in the marginal tax rate), and lines 13, 16 and 36, which Schedule MB428-A and line 42 read.
The second part exports line 57, Manitoba non-refundable tax credits, which line 61 reads. The
split is at line 41 because line 41 reads Schedule MB428-A, which reads lines 13 and 16.

The part files name the forms and their exports; line parts carry the capabilities. The Manitoba
manifest is partial and Manitoba is not yet listed, so the part is read as YAML and the kinds are
taken from the Manitoba package list in `support.py`, not from the engine.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"

# Part file, form name, exports.
FORMS = {
    "part 1": (
        "mb428_credits.yaml",
        "ca-mb/mb428_credits",
        [
            "ca-mb/mb428_bracket_rate_line_5",
            "ca-mb/mb428_tax_on_taxable_income_line_8",
            "ca-mb/worksheet_mb428_age_amount_line_4",
            "ca-mb/mb428_age_amount_claimed_line_10",
            "ca-mb/mb428_spouse_amount_line_13",
            "ca-mb/mb428_eligible_dependant_amount_line_16",
            "ca-mb/mb428_credits_subtotal_line_36",
            "ca-mb/mb428_amounts_transferred_from_spouse_line_40",
        ],
    ),
    "part 2": (
        "mb428_credits_part_2.yaml",
        "ca-mb/mb428_credits_part_2",
        ["ca-mb/mb428_non_refundable_credits_line_57"],
    ),
}
EXPORTS = [identifier for _, _, exports in FORMS.values() for identifier in exports]


def _part(which: str) -> dict[str, Any]:
    part = yaml.safe_load((PARTS / FORMS[which][0]).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


@pytest.mark.parametrize("which", FORMS)
def test_each_part_is_the_form_with_the_same_title_and_its_own_exports_and_no_steps(
    which: str,
) -> None:
    _, name, exports = FORMS[which]
    part = _part(which)

    assert part["form"] == {
        "name": name,
        "title": "Form MB428: Manitoba Tax",
        "required": True,
        "exports": exports,
    }
    assert part["capabilities"] == []


@pytest.mark.parametrize("identifier", EXPORTS)
def test_each_export_is_a_registered_non_negative_amount_kind(identifier: str) -> None:
    kinds = manitoba_kinds()

    assert identifier in kinds.identifiers()
    kind = kinds.kind(identifier)
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
