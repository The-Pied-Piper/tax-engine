"""Solidarity credit, the spouse answer (Schedule D line 40, 1 when the filer lived with a spouse).

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): Schedule D (TP-1.D.D-V, 2025-12) line 40: "On December 31, 2025, were you living with your
spouse?" The engine reads the form's own question, the optional input
`ca-qc/solidarity_lived_with_spouse_line_40` (1 or 0), checked by
`ca/yes_or_no_count`, a blank read as 1, then counted only when the filer had a spouse on
December 31 (the T1 answer,
`core/multiply_counts`), so line 40 typed without a spouse is ignored. The expected figures are
hand-computed from the printed figures, not an official example."""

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
        # Line 40 typed without a spouse is ignored.
        ({"spouse": 1, "had_spouse": 0}, "0"),
        ({"spouse": 0, "had_spouse": 1}, "0"),
        # Line 40 left blank with a spouse reads as yes.
        ({"had_spouse": 1}, "1"),
        # Unless the filer lived alone, which leaves the blank line 40 as no.
        ({"had_spouse": 1, "alone": 1}, "0"),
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
    steps = {step["produces"]["output"]: step for step in part["capabilities"]}
    assert steps["ca-qc/solidarity_lived_with_spouse_checked_line_40"] == {
        "name": "ca/yes_or_no_count",
        "consumes": {"count": "ca-qc/solidarity_lived_with_spouse_line_40"},
        "blank": {"count": "pass_on"},
        "produces": {"output": "ca-qc/solidarity_lived_with_spouse_checked_line_40"},
    }
    assert steps[IDENTIFIER] == {
        "name": "core/multiply_counts",
        "consumes": {
            "counts": [
                "ca-qc/solidarity_lived_with_spouse_checked_line_40",
                "ca-qc/solidarity_family_income_spouse",
                "ca-qc/solidarity_lived_with_spouse_possible",
            ]
        },
        "blank": {"ca-qc/solidarity_lived_with_spouse_checked_line_40": "1"},
        "produces": {"output": IDENTIFIER},
    }


def test_the_spouse_kind_is_a_registered_non_negative_count() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_SPOUSE
    assert isinstance(SOLIDARITY_SPOUSE, CountKind)
    assert non_negative(SOLIDARITY_SPOUSE)
