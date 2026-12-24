"""Form MB479 (2025) line 9, the basic credit for a spouse or common-law partner, as a part.

Form text (CRA 5007-tc-25e.txt): "Line 9: Basic credit for spouse or common-law partner Claim $195".
Guide 5007-PC: "Claim $195 if you had a spouse or common-law partner at the end of the year."

The line's figures are pinned by the line 12 and line 17 take-home tests, which compose this real
part over the T1 spouse answer, and by the end-to-end tests; this module pins the part's own steps
and kinds.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"


def _load(name: str) -> dict[str, Any]:
    part = yaml.safe_load((MB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_line_9_is_the_answer_the_checks_the_exclusions_the_claim_and_the_product() -> None:
    part = _load("mb479_line_9.yaml")

    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Had a spouse or common-law partner at the end of the year",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-mb/mb479_spouse_or_common_law_partner"},
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Spouse or common-law partner confined to a prison or a similar institution",
            "consumes": {"count": "ca-mb/mb479_spouse_confined_to_institution_line_9"},
            "blank": {"count": "0"},
            "produces": {"output": "ca-mb/mb479_spouse_confined_to_institution_line_9_checked"},
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Spouse or common-law partner claiming this credit for both of you",
            "consumes": {"count": "ca-mb/mb479_spouse_claiming_credit_line_7"},
            "blank": {"count": "0"},
            "produces": {"output": "ca-mb/mb479_spouse_claiming_credit_line_9_checked"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Multiplier that is 0 when the spouse or common-law partner credit cannot be "
            "claimed",
            "params": {"conditions": "ca-mb/basic_credit_spouse_exclusions"},
            "consumes": {
                "counts": [
                    "ca-mb/mb479_spouse_confined_to_institution_line_9_checked",
                    "ca-mb/mb479_spouse_claiming_credit_line_9_checked",
                    "ca-mb/mb479_spouse_or_common_law_partner",
                ],
                "amounts": [],
            },
            "produces": {"output": "ca-mb/mb479_basic_credit_spouse_exclusions_count_line_9"},
        },
        {
            "name": "core/credit_amount",
            "title": "Basic credit for spouse or common-law partner claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/basic_credit_spouse_line_9"},
            "produces": {"output": "ca-mb/mb479_basic_credit_spouse_claim_line_9"},
        },
        {
            "name": "core/times_count",
            "title": "Basic credit for spouse or common-law partner",
            "reference": "9",
            "unit": "ca/cad",
            "params": {"rounding": "ca-mb/cent_rounding"},
            "consumes": {
                "amount": "ca-mb/mb479_basic_credit_spouse_claim_line_9",
                "count": "ca-mb/mb479_basic_credit_spouse_exclusions_count_line_9",
            },
            "produces": {"output": "ca-mb/mb479_basic_credit_spouse_line_9"},
        },
    ]


def test_the_line_9_claim_and_count_kinds_are_registered_non_negative_kinds() -> None:
    claim = manitoba_kinds().kind("ca-mb/mb479_basic_credit_spouse_claim_line_9")
    count = manitoba_kinds().kind("ca-mb/mb479_spouse_or_common_law_partner")

    assert claim is mb_catalog.MB479_BASIC_CREDIT_SPOUSE_CLAIM_LINE_9
    assert isinstance(claim, AmountKind)
    assert non_negative(claim)
    assert count is mb_catalog.MB479_SPOUSE_OR_COMMON_LAW_PARTNER
    assert isinstance(count, CountKind)
    assert non_negative(count)
