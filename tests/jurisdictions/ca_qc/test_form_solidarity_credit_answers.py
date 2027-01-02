"""The solidarity tax credit's optional answers (Revenu Quebec TP-1.D.D-V (2025-12), Schedule D,
Part A) as the real input part declares them.

Line 12: "Did you live alone in a dwelling throughout 2025? (You are considered to have lived alone
if everyone you lived with was under 18.)" Lines 32 and 33 for a tenant or subtenant on December
31, 2025, lines 35 and 36 for an owner: the answer is tenant, subtenant or owner (1) or neither
(0), and the number of owners or tenants. A caller who gives no answer gets the default: not alone,
neither tenant nor owner, one owner or tenant (owner ruling 19 Nov 2026). The two yes or no answers
are checked by `ca/yes_or_no_count`, which refuses a count above 1.

Line 40 asks "On December 31, 2025, were you living with your spouse?": its own optional answer,
1 or 0, blank read as yes for a filer with a spouse, checked by `ca/yes_or_no_count`; it drives
the spouse amount and the couple
housing amount. Part B (lines 44 to 52, the spouse as tenant or owner) has no lines of its own:
only one spouse completes the schedule, so the tenant or owner answer and the number of owners or
tenants cover either spouse, as their basis text says.

Children: page 1 of the schedule says "In calculating the amount of your tax credit, we will take
into account the number of children under 18 for whom you or your spouse received the Family
Allowance (information we obtain from Retraite Québec)." The form prints no line for it, so the
engine asks two optional counts without a reference: the children not in shared custody (158 each)
and the children in shared custody (79 each), disjoint, each 0 when the caller gives no answer.
"""

from __future__ import annotations

import pytest
import yaml

from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_CHILDREN,
    SOLIDARITY_LIVED_ALONE_LINE_12,
    SOLIDARITY_LIVED_WITH_SPOUSE_LINE_40,
    SOLIDARITY_OCCUPANTS_LINES_33_36,
    SOLIDARITY_SHARED_CUSTODY_CHILDREN,
    SOLIDARITY_TENANT_OR_OWNER_LINES_32_36,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import (
    ALONE,
    CHILDREN,
    OCCUPANTS,
    SHARED_CUSTODY_CHILDREN,
    SPOUSE_ANSWER,
    TENANT,
    maximum_figure,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PART = QUEBEC_PARTS / "solidarity_credit_answers.yaml"
CHILDREN_PART = QUEBEC_PARTS / "solidarity_credit_children_inputs.yaml"
FORM = "ca-qc/solidarity_credit"


def test_the_parts_declare_the_six_answers_with_their_defaults() -> None:
    part = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM}
    children = yaml.safe_load(CHILDREN_PART.read_text(encoding="utf-8"))
    assert list(children) == ["form", "inputs"]
    assert children["form"] == {"name": FORM}
    assert part["inputs"] + children["inputs"] == [
        {
            "name": ALONE,
            "title": "Did you live alone in a dwelling throughout the year?",
            "reference": "12",
            "required": False,
            "default": "0",
            "basis": (
                "Did you live alone in a dwelling throughout 2025? (You are considered to have "
                "lived alone if everyone you lived with was under 18.)"
            ),
        },
        {
            "name": TENANT,
            "reference": "32 to 36",
            "required": False,
            "default": "0",
            "basis": (
                "Tenant, subtenant or owner of your place of residence on December 31, 2025 "
                "(you or your spouse; lines 32 to 36, or 44 to 52 for your spouse)"
            ),
        },
        {
            "name": OCCUPANTS,
            "reference": "33 and 36",
            "required": False,
            "default": "1",
            "basis": (
                "Number of owners or tenants of the dwelling (line 33 or 36, or line 46 or 52 "
                "for your spouse)"
            ),
        },
        {
            "name": SPOUSE_ANSWER,
            "title": "On December 31, were you living with your spouse?",
            "reference": "40",
            "required": False,
            "default": None,
            "basis": "On December 31, 2025, were you living with your spouse?",
        },
        {
            "name": CHILDREN,
            "title": "How many children under 18 are not in shared custody?",
            "required": False,
            "default": "0",
            "basis": (
                "Number of children under 18 for whom you or your spouse received the Family "
                "Allowance, not in shared custody"
            ),
        },
        {
            "name": SHARED_CUSTODY_CHILDREN,
            "title": "How many children under 18 are in shared custody?",
            "required": False,
            "default": "0",
            "basis": (
                "Number of children under 18 for whom you or your spouse received the Family "
                "Allowance, in shared custody"
            ),
        },
    ]


@pytest.mark.parametrize(
    "kind",
    [
        SOLIDARITY_LIVED_ALONE_LINE_12,
        SOLIDARITY_LIVED_WITH_SPOUSE_LINE_40,
        SOLIDARITY_TENANT_OR_OWNER_LINES_32_36,
        SOLIDARITY_OCCUPANTS_LINES_33_36,
        SOLIDARITY_CHILDREN,
        SOLIDARITY_SHARED_CUSTODY_CHILDREN,
    ],
)
def test_the_kinds_are_registered_non_negative_counts(kind: CountKind) -> None:
    assert quebec_kinds().kind(kind.identifier) is kind
    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)


@pytest.mark.parametrize(
    "identifier",
    [
        "ca-qc/solidarity_lived_alone_checked_line_12",
        "ca-qc/solidarity_spouse",
        "ca-qc/solidarity_housing_received",
        "ca-qc/solidarity_more_than_one_occupant",
    ],
)
def test_a_caller_who_gives_no_answer_gets_the_defaults(
    take_home_service: TakeHomeService, identifier: str
) -> None:
    assert maximum_figure(take_home_service, identifier) == 0


@pytest.mark.parametrize("answers", [{"alone": 2}, {"tenant": 2}, {"spouse": 2}])
def test_a_yes_or_no_answer_above_1_is_refused(
    take_home_service: TakeHomeService, answers: dict[str, int]
) -> None:
    with pytest.raises(InputAboveBoundError):
        maximum_figure(take_home_service, "ca-qc/solidarity_maximum_before_reduction", **answers)
