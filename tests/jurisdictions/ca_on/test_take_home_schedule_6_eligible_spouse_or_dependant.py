"""The flag Schedule 6 lines 21, 24 and 26 choose their printed figure by: whether the filer had an
eligible spouse or an eligible dependant (line 21: "If you had an eligible spouse or an eligible
dependant, enter $2,813. If not, enter $1,633.").

The part reads the T1's spouse or parent flag (`ca/t1_lines_copied_by_provinces.spouse_or_parent`,
worked out once from the two yes or no answers). The manifest part is loaded from the package; the
header and the form's export are made up here. A spouse answer, a parent answer or both give 1;
neither, or no answer, gives 0.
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

PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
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


def flag(take_home_service: TakeHomeService, spouse: int | None, parent: int | None) -> int:
    given = [
        Artifact(kind, value)
        for kind, value in (
            (SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, spouse),
            (PARENT_OF_A_CHILD, parent),
        )
        if value is not None
    ]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_ELIGIBLE_SPOUSE_OR_DEPENDANT).value


@pytest.mark.parametrize(
    ("spouse", "parent", "expected"),
    [(None, None, 0), (0, 0, 0), (1, None, 1), (None, 1, 1), (1, 1, 1)],
)
def test_the_flag_is_1_when_either_answer_is_yes(
    take_home_service: TakeHomeService, spouse: int | None, parent: int | None, expected: int
) -> None:
    assert flag(take_home_service, spouse, parent) == expected


def test_the_part_reads_the_t1_flag_through_first_record_count() -> None:
    path = FEDERAL_FORMS / "schedule_6" / "schedule_6_eligible_spouse_or_dependant.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_6"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/first_record_count"
    assert step["consumes"] == {"records": "ca/t1_lines_copied_by_provinces.spouse_or_parent"}
    assert step["produces"] == {"output": "ca/cwb_eligible_spouse_or_dependant"}
