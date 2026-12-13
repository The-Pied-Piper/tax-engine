"""Solidarity credit, the housing amount for children in shared custody (79 per child).

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): housing "supplément pour enfant": "enfant faisant l'objet d'une garde partagée" 79. Schedule
D (TP-1.D.D-V, 2025-12), page 1: the number of children under 18 for whom you or your spouse
received the Family Allowance comes from Retraite Québec, so the engine asks two optional counts
(see `test_form_solidarity_credit_answers`): the children not in shared custody and those in shared
custody. The step is `core/times_count`. The expected figures are hand-computed from the printed
figures, not an official example."""

from __future__ import annotations

from typing import Any

import yaml

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
IDENTIFIER = "ca-qc/solidarity_housing_shared_custody_children_amount"


def test_two_children_in_shared_custody_for_a_tenant(take_home_service: TakeHomeService) -> None:
    figure = maximum_figure(take_home_service, IDENTIFIER, tenant=1, children=2, shared_children=2)

    assert str(figure) == "158.00"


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
            "amount": "ca-qc/solidarity_housing_shared_custody_child_amount",
            "count": "ca-qc/solidarity_shared_custody_children",
        },
        "produces": {"output": IDENTIFIER},
    }


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT
    assert isinstance(SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT, AmountKind)
    assert non_negative(SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT)
