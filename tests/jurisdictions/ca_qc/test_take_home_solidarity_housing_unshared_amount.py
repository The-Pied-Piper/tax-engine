"""Solidarity credit, the unshared housing amount (746 alone, 906 for a couple).

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): housing "pour un couple" 906. Schedule D (TP-1.D.D-V, 2025-12) line 40: "On December 31,
2025, were you living with your spouse?" The engine reads the form's own question, the optional
input `ca-qc/solidarity_lived_with_spouse_line_40` (1 or 0, a blank read as 0), checked by
`ca/yes_or_no_count`, not the T1 answer. The step is `core/choose_by_count`; the couple alone takes
the couple amount. The expected figures are hand-computed from the printed figures, not an official
example."""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_HOUSING_UNSHARED_AMOUNT
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
IDENTIFIER = "ca-qc/solidarity_housing_unshared_amount"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({}, "746.00"),
        ({"spouse": 1}, "906.00"),
    ],
)
def test_unshared_amount_is_the_printed_figure(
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
        "name": "core/choose_by_count",
        "unit": "ca/cad",
        "consumes": {
            "count": "ca-qc/solidarity_spouse",
            "when_none": "ca-qc/solidarity_housing_single_amount",
            "when_any": "ca-qc/solidarity_housing_couple_amount",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_HOUSING_UNSHARED_AMOUNT
    assert isinstance(SOLIDARITY_HOUSING_UNSHARED_AMOUNT, AmountKind)
    assert non_negative(SOLIDARITY_HOUSING_UNSHARED_AMOUNT)
