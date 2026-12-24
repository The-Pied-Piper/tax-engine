"""Schedule 6 (5000-S6, 2025): the remaining printed conditions of an eligible spouse, as the real
manifest parts wire them.

Each condition is an optional answer, a count that is 1 for yes (the spouse or common-law partner
fails the condition) and 0 for no, checked by `ca/yes_or_no_count`, which refuses a count above 1; a
request that gives none is read as 0 (see `test_take_home_schedule_6_eligible_spouse.py` for the
narrowed count). The manifest parts are loaded from the package; the header and the form's export
are made up here.
"""

from __future__ import annotations

from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.federal_forms import FEDERAL_FORMS
from tests.jurisdictions.ca_on.conftest import TakeHomeService
from tests.kinds import bundled_kinds

PARTS = (
    "schedule_6_eligible_spouse_conditions_inputs.yaml",
    "schedule_6_eligible_spouse_conditions.yaml",
)
CONDITIONS = (
    "ca/cwb_partner_separate_and_apart_90_days",
    "ca/cwb_partner_not_resident_throughout_year",
    "ca/cwb_partner_full_time_student_without_eligible_dependant",
    "ca/cwb_partner_confined_90_days",
    "ca/cwb_partner_exempt_from_income_tax",
    "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death",
    "ca/cwb_partner_died_after_june_30_other_partner_on_december_31",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = "form:\n  name: ca/schedule_6\n  required: true\n  exports:\n" + "".join(
    f"    - {name}_checked\n" for name in CONDITIONS
)


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((FEDERAL_FORMS / "schedule_6" / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_input_part_declares_each_optional_answer_with_no_default() -> None:
    part = _part(PARTS[0])

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca/schedule_6"}
    assert [
        {key: declaration[key] for key in ("name", "required", "default")}
        for declaration in part["inputs"]
    ] == [{"name": name, "required": False, "default": None} for name in CONDITIONS]


def test_the_line_part_is_one_yes_or_no_check_per_condition_that_reads_a_blank_as_0() -> None:
    part = _part(PARTS[1])

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca/schedule_6"}
    assert [
        (step["name"], step["consumes"], step["blank"], step["produces"])
        for step in part["capabilities"]
    ] == [
        (
            "ca/yes_or_no_count",
            {"count": name},
            {"count": "0"},
            {"output": f"{name}_checked"},
        )
        for name in CONDITIONS
    ]


def _checked(take_home_service: TakeHomeService, name: str, answer: int | None) -> int:
    kinds = bundled_kinds()
    given = [] if answer is None else [Artifact(kinds.kind(name), answer)]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca/schedule_6"]
    value = sheet.get(kinds.kind(f"{name}_checked")).value
    assert isinstance(value, int)
    return value


@pytest.mark.parametrize("name", CONDITIONS)
@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_a_blank_answer_is_read_as_0(
    take_home_service: TakeHomeService, name: str, answer: int | None, expected: int
) -> None:
    assert _checked(take_home_service, name, answer) == expected


@pytest.mark.parametrize("name", CONDITIONS)
def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService, name: str) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, name, 2)
