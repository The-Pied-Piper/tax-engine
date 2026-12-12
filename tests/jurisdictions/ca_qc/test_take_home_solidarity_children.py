"""Solidarity credit, the children supplement of the housing component.

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): housing "supplément pour enfant": "enfant ne faisant pas l'objet d'une garde partagée" 158,
"enfant faisant l'objet d'une garde partagée" 79. Schedule D (TP-1.D.D-V, 2025-12), page 1: the
number of children under 18 for whom you or your spouse received the Family Allowance comes from
Retraite Québec, so the engine asks two optional counts (see `test_form_solidarity_credit_answers`):
the children not in shared custody and those in shared custody. The supplement belongs to the
housing component, so it is zero when the housing component is not received. The expected figures
are hand-computed from the printed figures, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_HOUSING_CHILD_SUPPLEMENT,
    SOLIDARITY_HOUSING_CHILD_SUPPLEMENT_CLAIMED,
    SOLIDARITY_HOUSING_CHILDREN_AMOUNT,
    SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
CENT = {"rounding": "ca-qc/cent_rounding"}
STEPS: dict[str, dict[str, Any]] = {
    "ca-qc/solidarity_housing_children_amount": {
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "amount": "ca-qc/solidarity_housing_child_amount",
            "count": "ca-qc/solidarity_children",
        },
        "produces": {"output": "ca-qc/solidarity_housing_children_amount"},
    },
    "ca-qc/solidarity_housing_shared_custody_children_amount": {
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "amount": "ca-qc/solidarity_housing_shared_custody_child_amount",
            "count": "ca-qc/solidarity_shared_custody_children",
        },
        "produces": {"output": "ca-qc/solidarity_housing_shared_custody_children_amount"},
    },
    "ca-qc/solidarity_housing_child_supplement": {
        "name": "core/sum",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "parts": [
                "ca-qc/solidarity_housing_children_amount",
                "ca-qc/solidarity_housing_shared_custody_children_amount",
            ]
        },
        "produces": {"output": "ca-qc/solidarity_housing_child_supplement"},
    },
    "ca-qc/solidarity_housing_child_supplement_claimed": {
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "amount": "ca-qc/solidarity_housing_child_supplement",
            "count": "ca-qc/solidarity_housing_received",
        },
        "produces": {"output": "ca-qc/solidarity_housing_child_supplement_claimed"},
    },
}


@pytest.mark.parametrize(
    ("identifier", "expected"),
    [
        ("ca-qc/solidarity_housing_children_amount", "316.00"),
        ("ca-qc/solidarity_housing_shared_custody_children_amount", "158.00"),
        ("ca-qc/solidarity_housing_child_supplement", "474.00"),
        ("ca-qc/solidarity_housing_child_supplement_claimed", "474.00"),
    ],
)
def test_two_children_and_two_in_shared_custody_for_a_tenant(
    take_home_service: TakeHomeService, identifier: str, expected: str
) -> None:
    figure = maximum_figure(take_home_service, identifier, tenant=1, children=2, shared_children=2)

    assert str(figure) == expected


def test_the_supplement_is_not_claimed_without_the_housing_component(
    take_home_service: TakeHomeService,
) -> None:
    figure = maximum_figure(
        take_home_service,
        "ca-qc/solidarity_housing_child_supplement_claimed",
        tenant=0,
        children=2,
        shared_children=2,
    )

    assert str(figure) == "0.00"


@pytest.mark.parametrize("identifier", list(STEPS))
def test_the_part_has_one_step_for_each_figure(identifier: str) -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    (step,) = [step for step in part["capabilities"] if step["produces"] == {"output": identifier}]
    assert step == STEPS[identifier]


@pytest.mark.parametrize(
    "kind",
    [
        SOLIDARITY_HOUSING_CHILDREN_AMOUNT,
        SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT,
        SOLIDARITY_HOUSING_CHILD_SUPPLEMENT,
        SOLIDARITY_HOUSING_CHILD_SUPPLEMENT_CLAIMED,
    ],
)
def test_the_kinds_are_registered_non_negative_amounts(kind: AmountKind) -> None:
    assert quebec_kinds().kind(kind.identifier) is kind
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
