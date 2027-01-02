"""NL428 (2025) line 96, the reduction for a spouse or common-law partner, as the part wires it.

Form text (Form NL428, CRA 5001-c-25e.txt): "Line 96 and line 61880: Reduction for spouse or
common-law partner Claim $557". The guide (5001-pc-25e.txt): "Claim $557 if you had a spouse or
common-law partner on December 31, 2025." The T1's one yes or no answer for that is read once and
the printed $557 is claimed with a partner; without one the line is blank.

Line 97 is claimed only if line 96 is not, so where an amount is claimed for an eligible dependant
on line 58160 beside a partner the filer lived apart from, line 96 is blank. The real manifest is
used.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
import yaml

import tax_engine.jurisdictions.ca_nl
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nl.catalog import (
    LOW_INCOME_REDUCTION_SPOUSE,
    NL428_REDUCTION_FOR_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_96,
)
from tax_engine.registrations import artifact_kinds
from tests.kinds import non_negative

D = Decimal
PARTS = Path(tax_engine.jurisdictions.ca_nl.__file__).parent / "manifests" / "2025"
LINE_PART = PARTS / "nl428_line_96.yaml"
FORM = "ca-nl/nl428"
LINE_96 = "ca-nl/nl428_reduction_for_spouse_or_common_law_partner_line_96"
PARTNER = {
    "ca/spouse_or_common_law_partner_on_december_31": "1",
    "ca/spouse_net_income_line_4": "40000",
}


def _line_96(given: dict[str, str]) -> Decimal | None:
    """Line 96's value, or None when the line is blank."""
    kinds = artifact_kinds()
    artifacts = []
    for name, value in given.items():
        kind = kinds.kind(name)
        typed = int(value) if isinstance(kind, CountKind) else D(value)
        artifacts.append(Artifact(kind, typed))
    request = TaxCalculationRequest(
        JurisdictionCode("CA-NL"), 2025, (Artifact(EMPLOYMENT_INCOME, D("70000")), *artifacts)
    )
    (sheet,) = build_tax_computation().compute(request)[FORM]
    artifact = sheet.get(kinds.kind(LINE_96))
    return None if artifact.is_blank else D(artifact.value)


@pytest.mark.parametrize("given", [{}, {"ca/spouse_or_common_law_partner_on_december_31": "0"}])
def test_line_96_is_blank_without_a_partner(given: dict[str, str]) -> None:
    assert _line_96(given) is None


def test_line_96_is_the_printed_557_with_a_partner() -> None:
    assert _line_96(PARTNER) == D("557.00")


def test_line_96_is_blank_when_the_reduction_goes_with_an_eligible_dependant() -> None:
    given = {
        **PARTNER,
        "ca/partner_lived_with_supported_or_supported_by": "0",
        "ca/eligible_dependant_net_income_line_4": "0",
    }

    assert _line_96(given) is None


def test_the_part_has_its_steps_and_line_96_in_order() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    steps = part["capabilities"]
    assert [step["name"] for step in steps] == [
        "core/first_record_count",
        "ca/count_by_conditions",
        "core/credit_amount",
        "core/amount_if_count",
    ]
    assert [step.get("reference") for step in steps] == [None, None, None, "96"]
    assert steps[3]["title"] == "Reduction for spouse or common-law partner"


@pytest.mark.parametrize(
    ("identifier", "constant"),
    [
        (LINE_96, NL428_REDUCTION_FOR_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_96),
        ("ca-nl/low_income_reduction_spouse", LOW_INCOME_REDUCTION_SPOUSE),
    ],
)
def test_the_new_kinds_are_registered_non_negative_decimal_amount_kinds(
    identifier: str, constant: AmountKind
) -> None:
    kind = artifact_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
