"""NB428 (2025) line 79, the reduction for an eligible dependant claimed on line 30400.

Form NB428 (CRA 5004-C, 5004-c-25e.txt): "Line 79 and line 61590: Reduction for an eligible
dependant claimed on line 30400 of your return Claim $802". The guide (5004-PC): "Claim $802 if you
claimed an amount for an eligible dependant on line 30400 of your return and you did not claim a
reduction for your spouse or common-law partner on line 78." Figures and the refusal beside line 78
are pinned end to end in `end_to_end/test_return_low_income_reduction_partner.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nb
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nb.support import new_brunswick_kinds
from tests.kinds import non_negative

NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nb/nb428_tax"}


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((NB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_line_79_is_the_printed_reduction_where_line_30400_is_claimed_and_not_beside_line_78() -> (
    None
):
    part = _part("nb428_line_79.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant claimed on line 30400 of your return",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_5.eligible_dependant_amount_allowed"},
            "produces": {"output": "ca-nb/nb428_eligible_dependant_amount_line_30400"},
        },
        {
            "name": "core/amount_by_band",
            "title": "Reduction for an eligible dependant, before the line 78 check",
            "unit": "ca/cad",
            "params": {"table": "ca-nb/low_income_reduction_dependant_gate"},
            "consumes": {"base": "ca-nb/nb428_eligible_dependant_amount_line_30400"},
            "produces": {
                "output": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79"
            },
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Most the reduction for an eligible dependant may be, less line 78",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79",
                "less": "ca-nb/nb428_low_income_reduction_spouse_line_78",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_dependant_most_line_79"},
        },
        {
            "name": "core/at_most",
            "title": "Reduction for an eligible dependant claimed on line 30400",
            "reference": "79",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79",
                "bound": "ca-nb/nb428_low_income_reduction_dependant_most_line_79",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_dependant_line_79"},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = new_brunswick_kinds().kind("ca-nb/nb428_low_income_reduction_dependant_line_79")

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
