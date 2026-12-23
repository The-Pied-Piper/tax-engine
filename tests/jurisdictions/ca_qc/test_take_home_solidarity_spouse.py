"""Solidarity credit, had a spouse on December 31 (1 when the filer had a spouse).

Source: Schedule D (TP-1.D.D-V, 2025-12) Part B: "Complete this part only if, on December 31, 2025,
you had a spouse"; the guide's (TP-1.G-V) definition of a spouse does not require living together,
and a spouse who did not live with the filer completes a separate Schedule D. The engine reads the
T1 identification form's checked spouse or common-law partner on December 31 answer, taken by
`core/first_record_count`, not line 40 "were you living with your spouse?". Without a partner
nothing changes. The expected figures are hand-computed, not an official example."""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_SPOUSE
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
IDENTIFIER = "ca-qc/solidarity_spouse"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({}, "0"),
        ({"spouse": 1}, "1"),
    ],
)
def test_the_spouse_answer_is_checked(
    take_home_service: TakeHomeService, answers: dict[str, int], expected: str
) -> None:
    figure = maximum_figure(take_home_service, IDENTIFIER, **answers)

    assert str(figure) == expected


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_the_step_produces_the_kind() -> None:
    part = _part()

    assert part["form"] == {"name": FORM}
    (step,) = [step for step in part["capabilities"] if step["produces"] == {"output": IDENTIFIER}]
    assert step == {
        "name": "core/first_record_count",
        "title": "Had a spouse on December 31",
        "consumes": {
            "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_spouse_kind_is_a_registered_non_negative_count() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_SPOUSE
    assert isinstance(SOLIDARITY_SPOUSE, CountKind)
    assert non_negative(SOLIDARITY_SPOUSE)
