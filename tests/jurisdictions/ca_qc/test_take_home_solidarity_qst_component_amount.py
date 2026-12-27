"""Solidarity credit, the QST component amount (the base amount 363 plus the living-alone amount).

Source: Quebec Ministry of Finance, fiche 110201, Table C.9, and the Revenu Quebec page "Calculation
of the Credit" (web pages, so the figures are a listed check). The step is `core/sum`. The
living-alone amount belongs to the QST component (owner ruling, 19 Nov 2026). The answers a caller
does not give take their defaults (not alone, neither tenant nor owner, one owner or tenant). The
expected figures are hand-computed from the printed figures, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_QST_COMPONENT_AMOUNT
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
IDENTIFIER = "ca-qc/solidarity_qst_component_amount"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({}, "363.00"),
        ({"alone": 1}, "535.00"),
        ({"alone": 1, "tenant": 1}, "535.00"),
        ({"spouse": 1}, "726.00"),
        # Line 40 typed without a spouse is ignored.
        ({"spouse": 1, "had_spouse": 0}, "363.00"),
    ],
)
def test_qst_component_amount_is_the_printed_figure(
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
        "name": "core/sum",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-qc/solidarity_qst_base_amount",
                "ca-qc/solidarity_living_alone_amount_claimed",
                "ca-qc/solidarity_qst_spouse_amount_claimed",
            ]
        },
        "produces": {"output": IDENTIFIER},
    }
    assert "reference" not in step
    assert "title" not in step


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_QST_COMPONENT_AMOUNT
    assert isinstance(SOLIDARITY_QST_COMPONENT_AMOUNT, AmountKind)
    assert non_negative(SOLIDARITY_QST_COMPONENT_AMOUNT)
