"""Solidarity credit, the QST spouse amount claimed (363 when the filer lived with a spouse).

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): QST "montant pour conjoint" 363. Schedule D (TP-1.D.D-V, 2025-12) line 40: "On December 31,
2025, were you living with your spouse?" The engine reads the form's own question, the optional
input `ca-qc/solidarity_lived_with_spouse_line_40` (1 or 0, a blank read as 0), checked by
`ca/yes_or_no_count`, not the T1 answer. The step is `core/times_count`. The expected figures are
hand-computed from the printed figures, not an official example."""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
IDENTIFIER = "ca-qc/solidarity_qst_spouse_amount_claimed"


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        ({}, "0.00"),
        ({"spouse": 1}, "363.00"),
    ],
)
def test_qst_spouse_amount_claimed_is_the_printed_figure(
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
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": {"rounding": "ca-qc/cent_rounding"},
        "consumes": {
            "amount": "ca-qc/solidarity_qst_spouse_amount",
            "count": "ca-qc/solidarity_spouse",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED
    assert isinstance(SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED, AmountKind)
    assert non_negative(SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED)
