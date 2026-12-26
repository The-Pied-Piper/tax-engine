"""NB428 (2025) line 78, the reduction for a spouse or common-law partner.

Form NB428 (CRA 5004-C, 5004-c-25e.txt): "Line 78 and line 61580: Reduction for spouse or
common-law partner Claim $802". The guide (5004-PC): "Claim $802 if you had a spouse or common-law
partner on December 31, 2025." Figures are pinned end to end in
`end_to_end/test_return_low_income_reduction_partner.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nb
from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_nb.support import new_brunswick_kinds
from tests.kinds import non_negative

NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nb/nb428_tax"}


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((NB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_line_78_is_the_printed_reduction_times_the_partner_answer() -> None:
    part = _part("nb428_line_78.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-nb/nb428_spouse_or_common_law_partner_on_december_31"},
        },
        {
            "name": "core/credit_amount",
            "title": "Printed reduction for a spouse or common-law partner",
            "unit": "ca/cad",
            "params": {"amount": "ca-nb/low_income_reduction_spouse"},
            "produces": {"output": "ca-nb/low_income_reduction_spouse"},
        },
        {
            "name": "core/times_count",
            "title": "Reduction for spouse or common-law partner",
            "reference": "78",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/low_income_reduction_spouse",
                "count": "ca-nb/nb428_spouse_or_common_law_partner_on_december_31",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_spouse_line_78"},
        },
    ]


def test_the_kinds_are_registered_non_negative_kinds() -> None:
    amount = new_brunswick_kinds().kind("ca-nb/nb428_low_income_reduction_spouse_line_78")
    answer = new_brunswick_kinds().kind("ca-nb/nb428_spouse_or_common_law_partner_on_december_31")

    assert isinstance(amount, AmountKind)
    assert non_negative(amount)
    assert isinstance(answer, CountKind)
