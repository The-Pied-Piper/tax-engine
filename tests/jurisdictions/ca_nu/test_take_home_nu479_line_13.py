"""NU479 (2025) line 13, the cost of living supplement for single parents.

Form text (Form NU479, CRA 5014-TC): "You can claim the supplement if you were a single parent at
any time in 2025 and your adjusted net income (line 5) is more than $60,000", "Line 12: Applicable
rate 2%" and "Line 13: Cost of living supplement (maximum $255.12)". The guide (CRA 5014-PC, "Cost
of living supplement for single parents") tests: not married or in a common-law partnership (or
living apart because the relationship broke down), and custody of a child. The engine maps that to
the Nunavut custody answer yes (custody of a child at least 50% of the time who is under 18, or 18
or older and dependent through an impairment, as the guide words it) and the T1's partner answer not
yes (a blank answer reads 0); the T1's parent answer is not read. Lines 11 and 12 feed an
apply_rate step (2% of line 11), a core/capped_amount step takes the lesser of that and 255.12 (a
ceiling, not a refusal), and core/times_count multiplies by the single-parent count.

By hand (line 5 at a salary-only filer): 70,000 has line 5 69,335.00, line 11 9,335.00 and 2% is
186.70 (below the maximum); 80,000 has line 5 78,974.00, line 11 18,974.00 and 2% is 379.48, so
255.12; 50,000 has line 5 below 60,000, so 0.00. A salary of 70,001.25 has line 5 of 69,336.24
(the enhanced CPP deduction is 665.01), line 11 of 9,336.24 and 2% is 186.7248, rounded to 186.72.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU479_COST_OF_LIVING_SUPPLEMENT_LINE_13,
    NU479_SINGLE_PARENT,
)
from tests.jurisdictions.ca_nu import nu479_support as s
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("70000", "186.70"), ("70001.25", "186.72"), ("80000", "255.12"), ("50000", "0.00")],
)
def test_line_13_is_2_percent_of_line_11_and_at_most_255_12_for_a_single_parent(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert s.supplement(s.net_income(D(salary)), True) == D(expected)
    result = s.sheet(tmp_path, salary, custody=1, partner=0, exports=s.ALL_LINES)

    assert s.figure(result, s.LINE_13) == D(expected)
    assert str(s.figure(result, s.LINE_13)) == expected


@pytest.mark.parametrize(
    ("custody", "partner", "single"),
    [
        (1, 0, True),
        (1, None, True),
        (1, 1, False),
        (0, 0, False),
        (0, 1, False),
        (None, None, False),
    ],
)
def test_line_13_is_claimed_only_with_a_custody_answer_of_yes_and_a_partner_answer_not_yes(
    tmp_path: Path, custody: int | None, partner: int | None, single: bool
) -> None:
    result = s.sheet(tmp_path, "80000", custody=custody, partner=partner, exports=s.ALL_LINES)

    value = s.figure(result, s.LINE_13)
    assert value == (D("255.12") if single else D("0.00"))
    assert str(value) == ("255.12" if single else "0.00")


@pytest.mark.parametrize(
    ("partner", "single", "claimed"),
    [(1, 1, True), (1, 0, False), (1, None, False), (0, 1, True), (0, 0, True), (None, 1, True)],
)
def test_line_13_is_claimed_for_a_filer_with_a_partner_on_december_31_who_was_single_earlier(
    tmp_path: Path, partner: int | None, single: int | None, claimed: bool
) -> None:
    result = s.sheet(
        tmp_path, "80000", custody=1, partner=partner, single=single, exports=s.ALL_LINES
    )

    assert s.figure(result, s.LINE_13) == (D("255.12") if claimed else D("0.00"))


def test_a_single_at_any_time_answer_above_1_is_refused(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        s.sheet(tmp_path, "80000", custody=1, partner=1, single=2, exports=s.ALL_LINES)


def test_the_part_is_the_two_answers_the_count_the_rate_the_cap_and_the_product() -> None:
    part = yaml.safe_load((s.NU_PARTS / "nu479_line_13.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": s.FORM_NAME}
    assert part["capabilities"] == [
        {
            "name": "ca/yes_or_no_count",
            "title": "Had custody of a child at least 50% of the time",
            "consumes": {"count": s.CUSTODY_INPUT},
            "blank": {"count": "0"},
            "produces": {"output": s.CUSTODY},
        },
        {
            "name": "core/first_record_count",
            "title": "Had a spouse or common-law partner at the end of the year",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces"
                ".spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": s.PARTNER},
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Was single at any time in 2025",
            "consumes": {"count": s.SINGLE_AT_ANY_TIME},
            "blank": {"count": "0"},
            "produces": {"output": s.SINGLE_AT_ANY_TIME_CHECKED},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Was a single parent",
            "params": {"conditions": s.SINGLE_PARENT_CONDITIONS},
            "consumes": {
                "counts": [s.CUSTODY_COUNTED, s.PARTNER, s.SINGLE_AT_ANY_TIME_CHECKED],
                "amounts": [],
            },
            "produces": {"output": s.SINGLE_PARENT},
        },
        {
            "name": "core/apply_rate",
            "title": "Cost of living supplement before the maximum",
            "unit": "ca/cad",
            "params": {"rate": s.SUPPLEMENT_RATE},
            "consumes": {"base": s.LINE_11},
            "produces": {"output": s.BEFORE_MAXIMUM},
        },
        {
            "name": "core/capped_amount",
            "title": "Cost of living supplement claim",
            "unit": "ca/cad",
            "params": {"cap": s.SUPPLEMENT_MAXIMUM},
            "consumes": {"base": s.BEFORE_MAXIMUM},
            "produces": {"output": s.CLAIM},
        },
        {
            "name": "core/times_count",
            "title": "Cost of living supplement",
            "reference": "13",
            "unit": "ca/cad",
            "params": {"rounding": s.CENT_ROUNDING},
            "consumes": {"amount": s.CLAIM, "count": s.SINGLE_PARENT},
            "produces": {"output": s.LINE_13},
        },
    ]


def test_the_supplement_is_a_non_negative_amount_kind() -> None:
    kind = nunavut_kinds().kind(s.LINE_13)

    assert kind is NU479_COST_OF_LIVING_SUPPLEMENT_LINE_13
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_the_single_parent_count_is_a_registered_non_negative_count_kind() -> None:
    kind = nunavut_kinds().kind(s.SINGLE_PARENT)

    assert kind is NU479_SINGLE_PARENT
    assert isinstance(kind, CountKind)
    assert non_negative(kind)


def test_a_t1_parent_answer_alone_is_no_single_parent(tmp_path: Path) -> None:
    kinds = nunavut_kinds()
    given = [
        Artifact(EMPLOYMENT_INCOME, D("80000")),
        Artifact(kinds.kind("ca/parent_of_a_child"), 1),
        Artifact(kinds.kind(s.T1_PARTNER), 0),
    ]
    (result,) = s.service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(given))
    )[s.FORM_NAME]

    assert s.figure(result, s.LINE_13) == D("0.00")
