"""The flag Schedule 6 lines 21, 24 and 26 choose their printed figure by: whether the filer had an
eligible spouse or an eligible dependant (line 21: "If you had an eligible spouse or an eligible
dependant, enter $2,813. If not, enter $1,633.").

The parts read the eligible spouse count (`ca/cwb_eligible_spouse`, narrowed by line 38101) and
the T1's parent answer. The manifest parts are loaded from the package; the header and the form's
export are made up here. An eligible spouse, a parent answer or both give 1; neither, or no answer,
gives 0, and a spouse who is not an eligible spouse (line 38101 answered no) counts as none.
"""

from __future__ import annotations

from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import (
    CWB_ELIGIBLE_SPOUSE_OR_DEPENDANT,
)
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    PARENT_OF_A_CHILD,
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    "schedule_6_line_38101_inputs.yaml",
    "schedule_6_line_38101.yaml",
    "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
    "schedule_6_partner_died_on_or_before_june_30.yaml",
    "schedule_6_eligible_spouse_conditions_inputs.yaml",
    "schedule_6_eligible_spouse_conditions.yaml",
    "schedule_6_eligible_spouse.yaml",
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
    "schedule_6_eligible_spouse_or_dependant.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca/schedule_6
      required: true
      exports:
        - ca/cwb_eligible_spouse_or_dependant
    """)


def flag(
    take_home_service: TakeHomeService,
    spouse: int | None,
    parent: int | None,
    line_38101: int | None = None,
    line_38100: int | None = None,
) -> int:
    given = [
        Artifact(kind, value)
        for kind, value in (
            (SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse),
            (PARENT_OF_A_CHILD, parent),
            (bundled_kinds().kind("ca/cwb_eligible_spouse_line_38101"), line_38101),
            (bundled_kinds().kind("ca/cwb_eligible_dependant_line_38100"), line_38100),
        )
        if value is not None
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_ELIGIBLE_SPOUSE_OR_DEPENDANT).value


@pytest.mark.parametrize(
    ("spouse", "parent", "line_38101", "expected"),
    [
        (None, None, None, 0),
        (0, 0, None, 0),
        (1, None, None, 1),
        (None, 1, None, 1),
        (1, 1, None, 1),
        (1, 0, 1, 1),
        (1, 0, 0, 0),
        (1, 1, 0, 1),
        (0, 0, 1, 0),
    ],
)
def test_the_flag_is_1_with_an_eligible_spouse_or_a_parent_answer(
    take_home_service: TakeHomeService,
    spouse: int | None,
    parent: int | None,
    line_38101: int | None,
    expected: int,
) -> None:
    assert flag(take_home_service, spouse, parent, line_38101) == expected


@pytest.mark.parametrize(("spouse", "expected"), [(0, 0), (1, 1)])
def test_a_parent_who_answers_no_on_line_38100_has_no_eligible_dependant(
    take_home_service: TakeHomeService, spouse: int, expected: int
) -> None:
    assert flag(take_home_service, spouse, 1, line_38100=0) == expected


def test_the_part_reads_the_eligible_spouse_and_the_parent_answer() -> None:
    path = FEDERAL_FORMS / "schedule_6" / "schedule_6_eligible_spouse_or_dependant.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_6"}
    (flag_step,) = part["capabilities"]
    assert flag_step["name"] == "ca/count_by_conditions"
    assert flag_step["params"] == {"conditions": "ca/cwb_eligible_spouse_or_dependant_conditions"}
    assert flag_step["consumes"] == {
        "counts": ["ca/cwb_eligible_spouse", "ca/cwb_eligible_dependant"],
        "amounts": [],
    }
    assert flag_step["produces"] == {"output": "ca/cwb_eligible_spouse_or_dependant"}
