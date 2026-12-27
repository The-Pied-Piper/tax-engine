"""Solidarity credit Schedule D line 12, the living-alone answer, claimed.

Schedule D (TP-1.D.D-V, 2025-12) asks line 12 "Did you live alone in a dwelling throughout
2025?" and line 40 "On December 31, 2025, were you living with your spouse?": one who lived alone
did not live with a spouse. The step is `core/count_at_most_figure_with_others`: the checked line 12
answer and the line 40 answer counted (`ca-qc/solidarity_spouse`) together may not exceed the
dataset's 1, and a yes on both is refused. Line 40 typed without a spouse is ignored, so it does not
conflict with line 12. The expected figures are hand-computed, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure

PART = "solidarity_credit_maximum.yaml"
IDENTIFIER = "ca-qc/solidarity_lived_alone_claimed_line_12"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({}, 0),
        ({"alone": 1}, 1),
        ({"spouse": 1}, 0),
        # Line 40 typed without a spouse is ignored, so it does not conflict with line 12.
        ({"alone": 1, "spouse": 1, "had_spouse": 0}, 1),
    ],
)
def test_lived_alone_claimed_is_the_checked_answer(
    take_home_service: TakeHomeService, answers: dict[str, int], expected: int
) -> None:
    assert maximum_figure(take_home_service, IDENTIFIER, **answers) == expected


def test_living_alone_and_living_with_a_spouse_together_are_refused(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(InputAboveBoundError):
        maximum_figure(take_home_service, IDENTIFIER, alone=1, spouse=1)


def test_the_step_checks_the_answer_against_the_spouse_answer() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    (step,) = [step for step in part["capabilities"] if step["produces"] == {"output": IDENTIFIER}]
    assert step == {
        "name": "core/count_at_most_figure_with_others",
        "params": {"maximum": "ca-qc/solidarity_living_alone_or_with_spouse_maximum"},
        "consumes": {
            "count": "ca-qc/solidarity_lived_alone_checked_line_12",
            "others": ["ca-qc/solidarity_spouse"],
        },
        "produces": {"output": IDENTIFIER},
    }
