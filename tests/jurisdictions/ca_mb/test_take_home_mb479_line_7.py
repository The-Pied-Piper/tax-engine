"""Form MB479 (2025) line 7, the basic credit, over the optional year of birth.

Form text (CRA 5007-tc-25e.txt): "Line 7: Basic credit 195.00". The amount is the
`ca-mb/personal_tax_credit_basic` dataset, claimed through core/credit_amount.

The form prints no age condition. The Manitoba guide, CRA 5007-PC (Form MB479, Personal tax
credit): "If you were under 19 years of age at the end of the year, you can only claim this credit
if one of the following applies to you: You had a spouse or common-law partner / You were a parent
/ You can claim the Manitoba homeowners affordability tax credit on your 2025 return". A filer
under 19 at the end of the year with no spouse, no child and no homeowners credit has no credit:
line 7 is 0.00. The year of birth is the T1's optional `ca/birth_year`; a request that leaves it
out claims the credit in full. The cutoff year is 2006 (age 19 on 31 December 2025); the 2026
cutoff is in the end-to-end test.

A filer under 19 can claim when "You can claim the Manitoba homeowners affordability tax credit on
your 2025 return": the guide's conditions for that credit are 16 years of age or older at the end
of the year and school tax paid on a principal residence (MB479 line 26 above 0, the lesser of the
school taxes and the base amount by the days at the address; 0 when there is no school tax or no
days). Line 26, not line 28, is read, so a filer whose advance (line 21) already paid the full
1,500 still counts as a homeowner. The conditions are the `ca-mb/personal_tax_credit_conditions`
dataset, counted by `ca/count_by_conditions` (the dataset's own tests pin its figures). A filer
under 19 also claims when the T1's optional answers say they had a spouse or common-law partner or
were a parent: the answers feed the same flag.

The guide's "Individuals who do not qualify" ("You cannot claim this credit if any of the following
applies") gives four more conditions, and it prints that the filer must have been a resident of
Manitoba at the end of the year; each is an optional yes or no answer of the T1 form `ca-mb/mb479`
(1 for yes, a blank read as 0, above 1 refused): claimed as a dependant on another person's Form
MB428; confined to a prison or a similar institution at the end of the year and there six months or
more during the year; the spouse or common-law partner claiming a transfer of the age or disability
amount on their Schedule MB(S2); another person claiming a transfer of the disability amount on
line 58480 of their Form MB428; not a resident of Manitoba at the end of the year. The
`ca-mb/personal_tax_credit_exclusions` dataset (its own tests
pin its figures) counts 0 when any answer is 1 or the can-claim count above is 0, else 1, and line 7
is the printed claim times that count: 195.00, or 0.00 when it does not qualify.

The test composes the real line 7 part and the T1 forms it reads over a test-local form declaration
(`age_support`), and types in only the salary and, in some tests, the year of birth.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.kinds import CountKind
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_mb.catalog import (
    MB479_BASIC_CREDIT_CAN_CLAIM,
    MB479_BASIC_CREDIT_LINE_7,
)
from tests.jurisdictions.ca_mb import age_support as s
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

D = Decimal
FORM_NAME = "ca-mb/mb479"
# Line 7 reads line 26 and the aged-16 flag (a step of line 28), so the lines 20 to 28 parts come.
LINES = (
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
)
LINE_7 = "ca-mb/mb479_basic_credit_line_7"
AGE_19 = "ca-mb/mb479_age_19_or_older"
AGE_16 = "ca-mb/mb479_age_16_or_older"
LINE_26 = "ca-mb/mb479_homeowners_credit_before_advance_line_26"
CLAIM = "ca-mb/mb479_basic_credit_claim_line_7"
CAN_CLAIM = "ca-mb/mb479_basic_credit_can_claim"
CHECK_TITLES = (
    "Claimed as a dependant on another person's Form MB428",
    "Confined to a prison or a similar institution",
    "Spouse or common-law partner claiming a transfer of the age or disability amount",
    "Another person claiming a transfer of the disability amount",
    "Not a resident of Manitoba at the end of the year",
    "Spouse or common-law partner claiming this credit for both of you",
)
LINE_28 = (
    "ca-mb/mb479_homeowners_affordability_credit_line_28"  # an output, so the form must list it
)
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
ADVANCE = "ca-mb/mb479_homeowners_advance_line_21"
DAYS = "ca-mb/mb479_days_at_address_line_24"
# The six optional answers (the four of "Individuals who do not qualify", then residency and one
# claim per couple), the checked count of each (a blank read as 0, above 1 refused) and the
# exclusions dataset count.
ANSWERS = (
    "ca-mb/mb479_claimed_as_dependant_line_7",
    "ca-mb/mb479_confined_to_institution_line_7",
    "ca-mb/mb479_spouse_transfer_line_7",
    "ca-mb/mb479_disability_transfer_line_7",
    "ca-mb/mb479_not_resident_line_7",
    "ca-mb/mb479_spouse_claiming_credit_line_7",
)
CHECKED = tuple(f"{answer}_checked" for answer in ANSWERS)
NOT_EXCLUDED = "ca-mb/mb479_basic_credit_exclusions_count_line_7"


def _line_7(
    tmp_path: Path,
    salary: str,
    year: int | None,
    homeowner: dict[str, str] | None = None,
    spouse: int | None = None,
    parent: int | None = None,
    answers: dict[str, int] | None = None,
) -> Decimal:
    """Line 7; `homeowner` gives lines 20, 21 and 24 by the keys school, advance, days; `spouse` and
    `parent` are the T1's optional yes or no answers; `answers` gives the form's by identifier."""
    identifiers = {"school": SCHOOL_TAXES, "advance": ADVANCE, "days": DAYS}
    given: list[Artifact[Any]] = [] if year is None else [Artifact(BIRTH_YEAR, year)]
    for key, amount in (homeowner or {}).items():
        given.append(Artifact(manitoba_kinds().kind(identifiers[key]), D(amount)))
    if spouse is not None:
        given.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse))
    if parent is not None:
        given.append(Artifact(PARENT_OF_A_CHILD, parent))
    for identifier, answer in (answers or {}).items():
        given.append(Artifact(manitoba_kinds().kind(identifier), answer))
    return s.value(
        s.sheet(tmp_path, FORM_NAME, salary, LINES, (LINE_7, LINE_28), tuple(given)), LINE_7
    )


@pytest.mark.parametrize("salary", ["10000", "200000"])
@pytest.mark.parametrize("year", [None, 1955, 1980, 2006])
def test_line_7_is_the_printed_claim_when_19_or_older_or_the_year_is_left_out(
    tmp_path: Path, salary: str, year: int | None
) -> None:
    assert _line_7(tmp_path, salary, year) == D("195.00")


@pytest.mark.parametrize("salary", ["10000", "200000"])
@pytest.mark.parametrize("year", [2007, 2009, 2025])
def test_line_7_is_zero_when_under_19_at_the_end_of_2025(
    tmp_path: Path, salary: str, year: int
) -> None:
    assert _line_7(tmp_path, salary, year) == D("0.00")


@pytest.mark.parametrize(
    ("year", "homeowner", "expected"),
    [
        # Aged 18, 17 and 16 at the end of 2025 with school tax paid and days at the address: line
        # 26 is the lesser of 1,800.00 and 1,500 x 200 / 365 = 821.92, so above 0 and it claims.
        (2007, {"school": "1800", "days": "200"}, "195.00"),
        (2008, {"school": "1800", "days": "200"}, "195.00"),
        (2009, {"school": "1800", "days": "200"}, "195.00"),
        # The advance of the full 1,500 makes line 28 0, but line 26 is still 1,500: a homeowner.
        (2008, {"school": "2000", "advance": "1500", "days": "365"}, "195.00"),
        # Aged 15 with school tax and days: not 16, so not a homeowner under the guide.
        (2010, {"school": "1800", "days": "200"}, "0.00"),
        # Aged 17 with no school tax, or with school tax and no days: line 26 is 0.
        (2008, {"days": "200"}, "0.00"),
        (2008, {"school": "1800"}, "0.00"),
        # 19 or older, and a blank year, are unchanged whatever the homeowner lines hold.
        (2006, {"school": "1800", "days": "200"}, "195.00"),
        (None, {"school": "1800", "days": "200"}, "195.00"),
    ],
)
def test_line_7_for_a_filer_under_19_reads_the_homeowners_credit_conditions(
    tmp_path: Path, year: int | None, homeowner: dict[str, str], expected: str
) -> None:
    assert _line_7(tmp_path, "10000", year, homeowner) == D(expected)


@pytest.mark.parametrize(("spouse", "parent"), [(1, None), (None, 1), (1, 1)])
def test_line_7_is_the_printed_claim_for_a_filer_under_19_with_a_spouse_or_a_parent(
    tmp_path: Path, spouse: int | None, parent: int | None
) -> None:
    assert _line_7(tmp_path, "10000", 2009, None, spouse, parent) == D("195.00")


def test_line_7_is_zero_for_a_filer_under_19_who_answers_no_to_both(tmp_path: Path) -> None:
    assert _line_7(tmp_path, "10000", 2009, None, 0, 0) == D("0.00")


@pytest.mark.parametrize("answer", ANSWERS)
def test_line_7_is_zero_when_one_of_the_five_conditions_is_answered_yes(
    tmp_path: Path, answer: str
) -> None:
    assert _line_7(tmp_path, "10000", 1980, answers={answer: 1}) == D("0.00")


def test_line_7_is_the_printed_claim_when_all_five_answers_are_no(tmp_path: Path) -> None:
    assert _line_7(tmp_path, "10000", 1980, answers=dict.fromkeys(ANSWERS, 0)) == D("195.00")


def test_line_7_is_zero_for_a_homeowner_under_19_who_answers_yes_to_one(tmp_path: Path) -> None:
    homeowner = {"school": "1800", "days": "200"}

    assert _line_7(tmp_path, "10000", 2008, homeowner) == D("195.00")
    assert _line_7(tmp_path / "yes", "10000", 2008, homeowner, answers={ANSWERS[2]: 1}) == D("0.00")


@pytest.mark.parametrize("answer", ANSWERS)
def test_an_answer_above_1_is_refused(tmp_path: Path, answer: str) -> None:
    with pytest.raises(InputAboveBoundError):
        _line_7(tmp_path, "10000", 1980, answers={answer: 2})


def test_the_part_is_the_flag_the_conditions_the_claim_and_the_product() -> None:
    part = yaml.safe_load((s.MB_PARTS / "mb479_line_7.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Aged 19 or older at the end of the year",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.age_19_or_older"},
            "blank": {"records": {"ca/age_19_or_older": "pass_on"}},
            "produces": {"output": AGE_19},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Can claim the basic credit",
            "params": {"conditions": "ca-mb/personal_tax_credit_conditions"},
            "consumes": {"counts": [AGE_19, AGE_16], "amounts": [LINE_26]},
            "blank": {"counts": "1"},
            "produces": {"output": CAN_CLAIM},
        },
        *(
            {
                "name": "ca/yes_or_no_count",
                "title": title,
                "consumes": {"count": answer},
                "blank": {"count": "0"},
                "produces": {"output": checked},
            }
            for title, answer, checked in zip(CHECK_TITLES, ANSWERS, CHECKED, strict=True)
        ),
        {
            "name": "ca/count_by_conditions",
            "title": "Multiplier that is 0 when a non-qualifying condition applies",
            "params": {"conditions": "ca-mb/personal_tax_credit_exclusions"},
            "consumes": {"counts": [*CHECKED, CAN_CLAIM], "amounts": []},
            "blank": {"counts": "1"},
            "produces": {"output": NOT_EXCLUDED},
        },
        {
            "name": "core/credit_amount",
            "title": "Basic credit claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/personal_tax_credit_basic"},
            "produces": {"output": CLAIM},
        },
        {
            "name": "core/times_count",
            "title": "Basic credit",
            "reference": "7",
            "unit": "ca/cad",
            "params": {"rounding": "ca-mb/cent_rounding"},
            "consumes": {"amount": CLAIM, "count": NOT_EXCLUDED},
            "produces": {"output": LINE_7},
        },
    ]


def test_the_basic_credit_is_a_non_negative_amount_kind() -> None:
    kind = manitoba_kinds().kind(LINE_7)

    assert kind is MB479_BASIC_CREDIT_LINE_7
    assert non_negative(kind)


def test_the_can_claim_count_is_a_registered_non_negative_count_kind() -> None:
    kind = manitoba_kinds().kind(CAN_CLAIM)

    assert kind is MB479_BASIC_CREDIT_CAN_CLAIM
    assert isinstance(kind, CountKind)
    assert non_negative(kind)
