"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part C, line 97, the spouse's premium, as the
Quebec take-home manifest wires it. Form text, confirmed on the ticket: "If you wish to pay your
spouse's premium, complete lines 91 through 97", and line 97 prints "+ 97". The wording of the line
itself is to be confirmed; the ticket's build plan gives it as the lesser of lines 93 and 96.

Line 97 replaces the lump input `ca-qc/schedule_k_spouse_premium_line_97`, which the take-home
declared while it skipped lines 91 to 96. Three steps: `core/lesser_of` of lines 93 and 96 (the
entered figure, a tie keeping line 93); `ca/count_by_conditions` (`ca-qc/schedule_k_pays_spouse_
premium_conditions`) counts 1 when the filer chose to pay the spouse's premium (the optional answer,
default 0) and had a spouse on December 31; `core/times_count` makes the figure 0 otherwise, as
Schedule P line 49 counts its spouse column. The kind keeps the identifier of the removed input,
now a computed line that line 98 reads. Line 83 and the spouse's boxes 74 and 75 are given
straight to the form. The expected figures are hand-computed, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import (
    PART_D,
    PAYS_SPOUSE_PREMIUM,
    SPOUSE_COLUMNS,
    SPOUSE_INDEX,
    spouse_part_d,
)
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME, SPOUSE_FLAG
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

LINE = "ca-qc/schedule_k_spouse_premium_line_97"
PARTS = (PART_D[0], *PART_D[11:22])
FILE = "tp1_schedule_k_line_97.yaml"
REMOVED_INPUT_PART = "tp1_schedule_k_line_97_input.yaml"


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
            "consumes": {"counts": [PAYS_SPOUSE_PREMIUM, SPOUSE_FLAG], "amounts": []},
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
        ("ca-qc/schedule_k_spouse_premium_entered_line_97", AmountKind),
        ("ca-qc/schedule_k_pays_spouse_premium_line_97", CountKind),
    ],
)
def test_the_kinds_are_registered_and_non_negative(identifier: str, kind_type: type) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, kind_type)
    assert non_negative(kind)
