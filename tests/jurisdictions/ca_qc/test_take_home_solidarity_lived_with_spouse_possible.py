"""Solidarity credit, whether a blank line 40 may be read as living with the spouse.

Schedule D (TP-1.D.D-V, 2025-12) lines 12 and 40. The step is `ca/count_by_conditions` with the
`ca-qc/solidarity_lived_with_spouse_conditions` dataset.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_LIVED_WITH_SPOUSE_POSSIBLE
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
IDENTIFIER = "ca-qc/solidarity_lived_with_spouse_possible"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [({}, 1), ({"alone": 1}, 0), ({"alone": 1, "spouse": 0}, 0), ({"spouse": 1}, 1)],
)
def test_living_alone_without_a_yes_on_line_40_rules_out_a_blank_yes(
    take_home_service: TakeHomeService, answers: dict[str, int], expected: int
) -> None:
    figure = maximum_figure(take_home_service, IDENTIFIER, **answers)

    assert figure == expected


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_step_produces_the_kind() -> None:
    (step,) = [s for s in _part()["capabilities"] if s["produces"] == {"output": IDENTIFIER}]

    assert step == {
        "name": "ca/count_by_conditions",
        "params": {"conditions": "ca-qc/solidarity_lived_with_spouse_conditions"},
        "consumes": {
            "counts": [
                "ca-qc/solidarity_lived_alone_checked_line_12",
                "ca-qc/solidarity_lived_with_spouse_line_40",
            ],
            "amounts": [],
        },
        "blank": {"counts": "0"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_count() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_LIVED_WITH_SPOUSE_POSSIBLE
    assert isinstance(SOLIDARITY_LIVED_WITH_SPOUSE_POSSIBLE, CountKind)
    assert non_negative(SOLIDARITY_LIVED_WITH_SPOUSE_POSSIBLE)
