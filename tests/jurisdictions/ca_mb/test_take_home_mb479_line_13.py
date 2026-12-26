"""Form MB479 (2025) line 13, the credit for an eligible dependant, as a part.

Form text (CRA 5007-tc-25e.txt): "Line 13: Credit for an eligible dependant claimed on line 58160 of
your Form MB428 Claim $195". Guide 5007-PC: "Claim $195 if you claimed the amount for an eligible
dependant on line 58160 of your Form MB428. You cannot claim this credit if you are claiming the
basic credit for a spouse or common-law partner on line 9."

The line's figures are pinned by the line 17 take-home test, which composes this real part over the
MB428 line 16 export, and by the end-to-end test; this module pins the part's own steps and kinds.
"""

from __future__ import annotations

import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca_mb.catalog import (
    MB479_ELIGIBLE_DEPENDANT_CREDIT_CAN_CLAIM,
    MB479_ELIGIBLE_DEPENDANT_CREDIT_LINE_13,
)
from tests.jurisdictions.ca_mb import age_support as s
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

LINE_16 = "ca-mb/mb428_eligible_dependant_amount_line_16"
LINE_9 = "ca-mb/mb479_basic_credit_spouse_line_9"
SOCIAL_ASSISTANCE = "ca-mb/mb479_dependant_social_assistance_line_13"
CONFINED = "ca-mb/mb479_dependant_confined_line_13"
COPY = "ca-mb/mb479_eligible_dependant_amount_line_58160"
CAN_CLAIM = "ca-mb/mb479_eligible_dependant_credit_can_claim"
CLAIM = "ca-mb/mb479_eligible_dependant_credit_claim_line_13"
LINE_13 = "ca-mb/mb479_eligible_dependant_credit_line_13"
BEFORE = "ca-mb/mb479_eligible_dependant_credit_before_exclusions_line_13"


def test_the_part_is_the_copy_the_conditions_the_claim_and_the_product() -> None:
    part = yaml.safe_load((s.MB_PARTS / "mb479_line_13.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amount for an eligible dependant claimed on line 58160 of your Form MB428",
            "unit": "ca/cad",
            "consumes": {"records": f"ca-mb/mb428_credits.{LINE_16.removeprefix('ca-mb/')}"},
            "blank": {"records": {LINE_16: "0"}},
            "produces": {"output": COPY},
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Dependant claimed on line 58160 received social assistance payments in 2025",
            "consumes": {"count": SOCIAL_ASSISTANCE},
            "blank": {"count": "0"},
            "produces": {"output": f"{SOCIAL_ASSISTANCE}_checked"},
        },
        {
            "name": "ca/yes_or_no_count",
            "title": (
                "Dependant claimed on line 58160 was confined to a prison or a similar institution"
            ),
            "consumes": {"count": CONFINED},
            "blank": {"count": "0"},
            "produces": {"output": f"{CONFINED}_checked"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Can claim the credit for an eligible dependant",
            "params": {"conditions": "ca-mb/eligible_dependant_credit_conditions"},
            "consumes": {
                "counts": [f"{SOCIAL_ASSISTANCE}_checked", f"{CONFINED}_checked"],
                "amounts": [COPY, LINE_9],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": CAN_CLAIM},
        },
        {
            "name": "core/credit_amount",
            "title": "Eligible dependant credit claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/eligible_dependant_credit_amount_line_13"},
            "produces": {"output": CLAIM},
        },
        {
            "name": "core/times_count",
            "title": (
                "Credit for an eligible dependant claimed on line 58160 of your Form MB428 "
                "before the non-qualifying conditions"
            ),
            "unit": "ca/cad",
            "params": {"rounding": "ca-mb/cent_rounding"},
            "consumes": {"amount": CLAIM, "count": CAN_CLAIM},
            "produces": {"output": BEFORE},
        },
        {
            "name": "core/times_count",
            "title": "Credit for an eligible dependant claimed on line 58160 of your Form MB428",
            "reference": "13",
            "unit": "ca/cad",
            "params": {"rounding": "ca-mb/cent_rounding"},
            "consumes": {
                "amount": BEFORE,
                "count": "ca-mb/mb479_personal_tax_credit_exclusions_count",
            },
            "produces": {"output": LINE_13},
        },
    ]


def test_the_credit_is_a_non_negative_amount_kind() -> None:
    kind = manitoba_kinds().kind(LINE_13)

    assert kind is MB479_ELIGIBLE_DEPENDANT_CREDIT_LINE_13
    assert non_negative(kind)


def test_the_can_claim_count_is_a_registered_non_negative_count_kind() -> None:
    kind = manitoba_kinds().kind(CAN_CLAIM)

    assert kind is MB479_ELIGIBLE_DEPENDANT_CREDIT_CAN_CLAIM
    assert isinstance(kind, CountKind)
    assert non_negative(kind)
