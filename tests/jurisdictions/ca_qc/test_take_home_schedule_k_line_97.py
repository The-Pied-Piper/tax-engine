"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 97, the spouse's premium, as the
Quebec take-home manifest wires it. Form text: "If you wish to pay your spouse's premium, complete
lines 91 through 97" and, on line 97, "Enter the amount from line 93 or line 96, whichever is less.
+ 97".

Line 97 is a computed line that line 98 reads (`ca-qc/schedule_k_spouse_premium_line_97`). Three
steps: `core/lesser_of` of lines 93 and 96 (the entered figure, a tie keeping line 93);
`ca/count_by_conditions` (`ca-qc/schedule_k_pays_spouse_premium_conditions`) counts 1 when the
filer chose to pay the spouse's premium (the checked optional answer, default 0) and had a spouse
on December 31; `core/times_count` makes the figure 0 otherwise, as Schedule P line 49 counts its
spouse column. Line 83 and the spouse's boxes 74 and 75 are given straight to the form. The
expected figures are hand-computed, not an official example.

A fourth step, `core/times_count` of the same entered figure by the spouse count alone
(`ca-qc/schedule_k_spouse_on_december_31`), is the spouse's premium payable
(`ca-qc/schedule_k_spouse_premium_payable`): line 97's spouse gate without the answer "If you wish
to pay your spouse's premium". Schedule B Part C line 36 reads it (the guide, TP-1.G-V (2025-12),
page 62, line 447: "The maximum premium for 2025 is $755 (per spouse, in the case of a couple)").
The form exports it, and line 90, for that line.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_SPOUSE_PREMIUM_PAYABLE
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import (
    PART_D,
    SPOUSE_COLUMNS,
    SPOUSE_INDEX,
    spouse_part_d,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME, SPOUSE_FLAG
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_spouse_premium_line_97"
PARTS = (PART_D[0], *PART_D[11:23])
FILE = "tp1_schedule_k_line_97.yaml"
PAYS_SPOUSE_PREMIUM_CHECKED = "ca-qc/schedule_k_pays_spouse_premium_checked"
REMOVED_INPUT_PART = "tp1_schedule_k_line_97_input.yaml"
PAYABLE = SCHEDULE_K_SPOUSE_PREMIUM_PAYABLE.identifier


@pytest.mark.parametrize("key", list(SPOUSE_COLUMNS))
def test_line_97_is_the_lesser_of_lines_93_and_96_for_a_spouse_who_chose_to_pay(
    take_home_service: TakeHomeService, key: tuple[str, str, str]
) -> None:
    sheet = spouse_part_d(take_home_service, key, PARTS)

    assert (
        str(sheet.get(quebec_kinds().kind(LINE)).value) == SPOUSE_COLUMNS[key][SPOUSE_INDEX["97"]]
    )


@pytest.mark.parametrize(("spouse", "pays"), [(1, 0), (0, 1)])
def test_line_97_is_0_without_the_choice_to_pay_or_without_a_spouse(
    take_home_service: TakeHomeService, spouse: int, pays: int
) -> None:
    sheet = spouse_part_d(take_home_service, ("766.00", "6", "0"), PARTS, spouse=spouse, pays=pays)

    assert str(sheet.get(quebec_kinds().kind(LINE)).value) == "0.00"


@pytest.mark.parametrize(("spouse", "pays", "expected"), [(1, 0, "434.47"), (0, 1, "0.00")])
def test_the_spouse_premium_payable_needs_a_spouse_but_not_the_choice_to_pay(
    take_home_service: TakeHomeService, spouse: int, pays: int, expected: str
) -> None:
    # Line 83 of 744.80 and the spouse's boxes 74 and 75 of 3 and 2 give line 97 of 434.47.
    sheet = spouse_part_d(take_home_service, ("744.80", "3", "2"), PARTS, spouse=spouse, pays=pays)

    assert str(sheet.get(quebec_kinds().kind(PAYABLE)).value) == expected


def test_the_real_form_exports_line_90_and_the_spouse_premium_payable() -> None:
    declaration = yaml.safe_load((QUEBEC_PARTS / "tp1_schedule_k.yaml").read_text("utf-8"))

    assert {"ca-qc/schedule_k_premium_line_90", PAYABLE} <= set(declaration["form"]["exports"])


def test_the_part_is_the_lesser_of_the_conditions_count_and_the_gated_line() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / FILE).read_text("utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "core/lesser_of",
            "title": "Premium for the spouse (entered)",
            "unit": "ca/cad",
            "consumes": {
                "amounts": [
                    "ca-qc/schedule_k_spouse_premium_after_months_line_93",
                    "ca-qc/schedule_k_spouse_premium_remaining_line_96",
                ]
            },
            "produces": {"output": "ca-qc/schedule_k_spouse_premium_entered_line_97"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Pays the spouse's premium",
            "params": {"conditions": "ca-qc/schedule_k_pays_spouse_premium_conditions"},
            "consumes": {"counts": [PAYS_SPOUSE_PREMIUM_CHECKED, SPOUSE_FLAG], "amounts": []},
            "produces": {"output": "ca-qc/schedule_k_pays_spouse_premium_line_97"},
        },
        {
            "name": "core/times_count",
            "reference": "97",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/schedule_k_spouse_premium_entered_line_97",
                "count": "ca-qc/schedule_k_pays_spouse_premium_line_97",
            },
            "produces": {"output": LINE},
        },
        {
            "name": "core/times_count",
            "title": "Premium payable by the spouse",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/schedule_k_spouse_premium_entered_line_97",
                "count": SPOUSE_FLAG,
            },
            "produces": {"output": PAYABLE},
        },
    ]


def test_no_part_declares_line_97_as_an_input_any_more() -> None:
    declared: list[Any] = []
    for path in QUEBEC_PARTS.glob("*.yaml"):
        declared.extend(
            item["name"]
            for item in (yaml.safe_load(path.read_text("utf-8")) or {}).get("inputs", [])
        )

    assert not (QUEBEC_PARTS / REMOVED_INPUT_PART).exists()
    assert LINE not in declared


@pytest.mark.parametrize(
    ("identifier", "kind_type"),
    [
        (LINE, AmountKind),
        (PAYABLE, AmountKind),
        ("ca-qc/schedule_k_spouse_premium_entered_line_97", AmountKind),
        ("ca-qc/schedule_k_pays_spouse_premium_line_97", CountKind),
    ],
)
def test_the_kinds_are_registered_and_non_negative(identifier: str, kind_type: type) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, kind_type)
    assert non_negative(kind)
