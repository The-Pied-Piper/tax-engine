"""Solidarity credit, the partner: the spouse answer, the QST spouse amount and the housing basic
amount for a couple.

Source: Quebec Ministry of Finance, fiche 110201, Table C.9 (a web page, so the figures are a listed
check): QST "montant pour conjoint" 363; housing "pour un couple" 906; "pour propriétaires ou
locataires multiples" 906. Schedule D (TP-1.D.D-V, 2025-12) line 40: "On December 31, 2025, were
you living with your spouse?" The engine reads the answer the Quebec T1 form already asks (a spouse
or common-law partner on December 31, 1 or 0, a blank read as 0), as Schedule 6 does, so no new
question is asked. The couple amount applies when the number of owners or tenants (lines 33 and 36)
is 1 or 2, the couple alone; a larger number shares 906 x 2 among them (the reading of the fiche
that the ticket settled). Without a partner nothing changes. The expected figures are hand-computed
from the printed figures, not an official example.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_HOUSEHOLD,
    SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_SPOUSE,
    SOLIDARITY_HOUSING_UNSHARED_AMOUNT,
    SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED,
    SOLIDARITY_SPOUSE,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import maximum_figure
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = "solidarity_credit_maximum.yaml"
FORM = "ca-qc/solidarity_credit"
CENT = {"rounding": "ca-qc/cent_rounding"}
STEPS: dict[str, dict[str, Any]] = {
    "ca-qc/solidarity_spouse": {
        "name": "core/first_record_count",
        "consumes": {
            "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
        },
        "produces": {"output": "ca-qc/solidarity_spouse"},
    },
    "ca-qc/solidarity_qst_spouse_amount_claimed": {
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "amount": "ca-qc/solidarity_qst_spouse_amount",
            "count": "ca-qc/solidarity_spouse",
        },
        "produces": {"output": "ca-qc/solidarity_qst_spouse_amount_claimed"},
    },
    "ca-qc/solidarity_housing_multiple_amount_for_spouse": {
        "name": "core/times_count",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "amount": "ca-qc/solidarity_housing_multiple_amount",
            "count": "ca-qc/solidarity_spouse",
        },
        "produces": {"output": "ca-qc/solidarity_housing_multiple_amount_for_spouse"},
    },
    "ca-qc/solidarity_housing_multiple_amount_for_household": {
        "name": "core/sum",
        "unit": "ca/cad",
        "params": CENT,
        "consumes": {
            "parts": [
                "ca-qc/solidarity_housing_multiple_amount",
                "ca-qc/solidarity_housing_multiple_amount_for_spouse",
            ]
        },
        "produces": {"output": "ca-qc/solidarity_housing_multiple_amount_for_household"},
    },
    "ca-qc/solidarity_housing_unshared_amount": {
        "name": "core/choose_by_count",
        "unit": "ca/cad",
        "consumes": {
            "count": "ca-qc/solidarity_spouse",
            "when_none": "ca-qc/solidarity_housing_single_amount",
            "when_any": "ca-qc/solidarity_housing_couple_amount",
        },
        "produces": {"output": "ca-qc/solidarity_housing_unshared_amount"},
    },
}


@pytest.mark.parametrize(
    ("identifier", "answers", "expected"),
    [
        ("ca-qc/solidarity_spouse", {}, "0"),
        ("ca-qc/solidarity_spouse", {"spouse": 1}, "1"),
        ("ca-qc/solidarity_qst_spouse_amount_claimed", {}, "0.00"),
        ("ca-qc/solidarity_qst_spouse_amount_claimed", {"spouse": 1}, "363.00"),
        ("ca-qc/solidarity_housing_multiple_amount_for_household", {}, "906.00"),
        ("ca-qc/solidarity_housing_multiple_amount_for_household", {"spouse": 1}, "1812.00"),
        ("ca-qc/solidarity_housing_unshared_amount", {}, "746.00"),
        ("ca-qc/solidarity_housing_unshared_amount", {"spouse": 1}, "906.00"),
    ],
)
def test_the_partner_figures(
    take_home_service: TakeHomeService, identifier: str, answers: dict[str, int], expected: str
) -> None:
    assert str(maximum_figure(take_home_service, identifier, **answers)) == expected


@pytest.mark.parametrize("identifier", list(STEPS))
def test_the_part_has_one_step_for_each_figure(identifier: str) -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    (step,) = [step for step in part["capabilities"] if step["produces"] == {"output": identifier}]
    assert step == STEPS[identifier]


@pytest.mark.parametrize(
    "kind",
    [
        SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED,
        SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_SPOUSE,
        SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_HOUSEHOLD,
        SOLIDARITY_HOUSING_UNSHARED_AMOUNT,
    ],
)
def test_the_amount_kinds_are_registered_non_negative_amounts(kind: AmountKind) -> None:
    assert quebec_kinds().kind(kind.identifier) is kind
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_the_spouse_kind_is_a_registered_non_negative_count() -> None:
    assert quebec_kinds().kind("ca-qc/solidarity_spouse") is SOLIDARITY_SPOUSE
    assert isinstance(SOLIDARITY_SPOUSE, CountKind)
    assert non_negative(SOLIDARITY_SPOUSE)
