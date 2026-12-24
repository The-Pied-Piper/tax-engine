"""BC479 (2025) lines 9, 10 and 44, the optional yes or no answers that bar a credit: the
input part `bc479_exclusions_input.yaml` and the kinds it declares. The behaviour is checked end to
end in `end_to_end/test_bc479_exclusions.py`."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import tax_engine.jurisdictions.ca_bc
from tax_engine.domain.kinds import CountKind
from tax_engine.registrations import artifact_kinds
from tests.kinds import non_negative

BC479 = "ca-bc/bc479"
BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
CONFINED = "ca-bc/bc479_confined_to_prison_over_six_months"
DIED = "ca-bc/bc479_return_of_a_person_who_died"
BANKRUPT = "ca-bc/bc479_bankruptcy_return"
NOT_RESIDENT = "ca-bc/bc479_not_resident_on_december_31"
EXEMPT = "ca-bc/bc479_exempt_from_income_tax"
FOREIGN = "ca-bc/bc479_foreign_country_employee"
PARTNER_NOT_RESIDENT = "ca-bc/bc479_partner_not_resident_on_december_31"
PARTNER_CONFINED = "ca-bc/bc479_partner_confined_to_prison_over_six_months"
PARTNER_EXEMPT = "ca-bc/bc479_partner_exempt_from_income_tax"
PARTNER_INCARCERATED = "ca-bc/bc479_partner_incarcerated"
PARTNER_EXEMPTED = "ca-bc/bc479_partner_exempted_from_income_tax"
PARTNER_DIED = "ca-bc/bc479_partner_died_in_the_year"
PARTNER_CLAIMING_SALES = "ca-bc/bc479_partner_claiming_sales_tax_credit"
PARTNER_CLAIMING_RENTERS = "ca-bc/bc479_partner_claiming_renters_credit"
ANSWERS = (
    CONFINED,
    DIED,
    BANKRUPT,
    NOT_RESIDENT,
    EXEMPT,
    FOREIGN,
    PARTNER_NOT_RESIDENT,
    PARTNER_CONFINED,
    PARTNER_EXEMPT,
    PARTNER_INCARCERATED,
    PARTNER_EXEMPTED,
    PARTNER_DIED,
    PARTNER_CLAIMING_SALES,
    PARTNER_CLAIMING_RENTERS,
)
SALES_ALLOWED = "ca-bc/bc479_sales_tax_credit_not_barred"
RENTERS_ALLOWED = "ca-bc/bc479_renters_credit_not_barred"
SPOUSE_ALLOWED = "ca-bc/bc479_spouse_credit_not_barred"


def test_the_inputs_part_declares_fourteen_optional_count_inputs() -> None:
    part = yaml.safe_load((BC_PARTS / "bc479_exclusions_input.yaml").read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": BC479}
    assert [declaration["name"] for declaration in part["inputs"]] == list(ANSWERS)
    for declaration in part["inputs"]:
        assert declaration["required"] is False
        assert declaration["default"] is None
        assert "unit" not in declaration


@pytest.mark.parametrize("name", [*ANSWERS, SALES_ALLOWED, RENTERS_ALLOWED, SPOUSE_ALLOWED])
def test_the_answers_and_the_counts_are_registered_non_negative_count_kinds(name: str) -> None:
    kind = artifact_kinds().kind(name)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
