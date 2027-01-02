"""NU479 line 13's custody test from the answers a filer gives (`nu479_line_13_custody.yaml`).

Guide 5014-PC, "Cost of living supplement for single parents": "You have custody of a child, for at
least 50% of the time, who is under 18 years of age". A parent who claims an eligible dependant has
that child in their custody unless they answered no to the custody question; a custody answer of
yes counts by itself.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.registrations import artifact_kinds

LINE_13 = "ca-nu/nu479_cost_of_living_supplement_line_13"
PARENT = "ca/parent_of_a_child"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
CUSTODY = "ca-nu/nu479_custody_of_a_child"


def _line_13(year: int, answers: dict[str, Any]) -> Decimal:
    kinds = artifact_kinds()
    given: list[Artifact[Any]] = [Artifact(kinds.kind("ca/employment_income"), Decimal("90000"))]
    given += [Artifact(kinds.kind(name), value) for name, value in answers.items()]
    request = TaxCalculationRequest(JurisdictionCode("CA-NU"), year, tuple(given))
    (nu479,) = build_tax_computation().compute(request)["ca-nu/nu479"]
    kind = kinds.kind(LINE_13)
    assert isinstance(kind, AmountKind)
    return nu479.get(kind).value


@pytest.mark.parametrize(
    ("year", "maximum"), [(2025, "255.12"), (2026, "255.12"), (2027, "255.12")]
)
def test_a_single_parent_who_claims_the_dependant_gets_the_supplement(
    year: int, maximum: str
) -> None:
    assert _line_13(year, {PARENT: 1, DEPENDANT: Decimal("0")}) == Decimal(maximum)


@pytest.mark.parametrize(
    ("answers", "line_13"),
    [
        ({PARENT: 1}, "0.00"),
        ({DEPENDANT: Decimal("0")}, "0.00"),
        ({PARENT: 1, DEPENDANT: Decimal("-100")}, "255.12"),
        ({PARENT: 1, DEPENDANT: Decimal("0"), CUSTODY: 0}, "0.00"),
        ({CUSTODY: 1}, "255.12"),
    ],
)
def test_the_custody_answer_is_kept_and_both_other_answers_are_needed(
    answers: dict[str, Any], line_13: str
) -> None:
    assert _line_13(2025, answers) == Decimal(line_13)
