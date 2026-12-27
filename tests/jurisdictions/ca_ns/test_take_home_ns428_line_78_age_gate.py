"""NS428 (2025) low-income tax reduction (lines 65 to 85): who can claim it.

Nova Scotia guide (CRA 5003-PC), "Nova Scotia low-income tax reduction": "You can claim the Nova
Scotia low-income tax reduction if you were a resident of Nova Scotia on December 31, 2025, and any
of the following conditions applied to you: You were 19 years of age or older / You had a spouse or
common-law partner / You were a parent". A filer under 19 with neither has no reduction, so the
amount line 84 reads is 0.00 and line 84 is 0.00; a blank year of birth claims in full.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_ns.catalog as ns_catalog
from tax_engine.domain.errors import ValidationError
from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_ns import ns428_tax_support as s
from tests.jurisdictions.ca_ns.support import nova_scotia_kinds
from tests.kinds import non_negative

SPOUSE = {
    "ca/spouse_or_common_law_partner_on_december_31": "1",
    "ca/spouse_net_income_line_4": "0",
}
PARENT = {"ca/parent_of_a_child": "1"}


@pytest.mark.parametrize(
    ("given", "line_84"),
    [
        ({"ca/birth_year": "2008"}, "0.00"),
        ({"ca/birth_year": "2007"}, "0.00"),
        ({"ca/birth_year": "2006"}, "157.25"),
        ({"ca/birth_year": "2008", **SPOUSE}, "450.00"),
        ({"ca/birth_year": "2008", **PARENT}, "150.00"),
        ({}, "157.25"),
    ],
)
# Born 2008 pays no CPP (under 18), so the net income is 18,000: 150.00 is the reduction there and
# a spouse adds the 300 of line 72. Born 2006 pays CPP, so 157.25.
def test_line_84_for_a_filer_under_19(tmp_path: Path, given: dict[str, str], line_84: str) -> None:
    assert str(s.line(tmp_path, "18000", s.LINE_84, given)) == line_84


@pytest.mark.parametrize(
    ("given", "line_84"),
    [
        ({"ca-ns/ns428_spouse_claiming_reduction": "1"}, "0.00"),
        ({"ca-ns/ns428_spouse_claiming_reduction": "0"}, "157.25"),
        ({"ca/birth_year": "2008", **SPOUSE, "ca-ns/ns428_spouse_claiming_reduction": "1"}, "0.00"),
    ],
)
def test_line_84_is_0_when_the_partner_is_claiming_the_reduction(
    tmp_path: Path, given: dict[str, str], line_84: str
) -> None:
    assert str(s.line(tmp_path, "18000", s.LINE_84, given)) == line_84


PRISON = "ca-ns/ns428_confined_to_institution_line_78"


@pytest.mark.parametrize(
    ("given", "line_84"),
    [
        ({"ca/birth_year": "2006", PRISON: "1"}, "0.00"),
        ({"ca/birth_year": "2006", PRISON: "0"}, "157.25"),
        ({PRISON: "1"}, "0.00"),
        ({"ca/birth_year": "2008", **SPOUSE, PRISON: "1"}, "0.00"),
    ],
)
def test_line_84_is_0_when_the_filer_was_confined_to_a_prison(
    tmp_path: Path, given: dict[str, str], line_84: str
) -> None:
    assert str(s.line(tmp_path, "18000", s.LINE_84, given)) == line_84


@pytest.mark.parametrize(
    "name", ["ca-ns/ns428_spouse_claiming_reduction", "ca-ns/ns428_confined_to_institution_line_78"]
)
def test_an_answer_above_1_is_refused(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValidationError):
        s.line(tmp_path, "18000", s.LINE_84, {name: "2"})


def test_the_claimable_amount_is_line_76_or_0_00(tmp_path: Path) -> None:
    assert s.line(tmp_path, "18000", s.CLAIMABLE, {}) == s.line(tmp_path, "18000", s.LINE_76, {})
    assert str(s.line(tmp_path, "18000", s.CLAIMABLE, {"ca/birth_year": "2008"})) == "0.00"


def test_the_part_is_the_flag_the_conditions_and_the_gated_line_76() -> None:
    steps = s.part("ns428_line_78_age_gate.yaml")["capabilities"]

    assert [step["name"] for step in steps] == [
        "core/first_record_count",
        "ca/count_by_conditions",
        "ca/yes_or_no_count",
        "ca/yes_or_no_count",
        "ca/count_by_conditions",
        "core/times_count",
    ]
    assert steps[1]["params"] == {"conditions": "ca-ns/low_income_reduction_conditions"}
    assert steps[4]["params"] == {"conditions": "ca-ns/low_income_reduction_exclusions"}
    assert steps[4]["consumes"]["counts"] == [
        "ca-ns/ns428_spouse_claiming_reduction_checked",
        "ca-ns/ns428_confined_to_institution_line_78_checked",
        "ca-ns/ns428_low_income_reduction_can_claim",
    ]
    assert steps[5]["consumes"] == {
        "amount": s.LINE_76,
        "count": "ca-ns/ns428_low_income_reduction_exclusions_count",
    }
    assert steps[5]["produces"] == {"output": s.CLAIMABLE}


def test_the_kinds_are_registered_non_negative_kinds() -> None:
    claimable = nova_scotia_kinds().kind(s.CLAIMABLE)
    can_claim = nova_scotia_kinds().kind("ca-ns/ns428_low_income_reduction_can_claim")

    assert isinstance(claimable, AmountKind)
    assert isinstance(can_claim, CountKind)
    assert non_negative(claimable)
    assert non_negative(can_claim)
    assert claimable is ns_catalog.NS428_LOW_INCOME_REDUCTION_CLAIMABLE
