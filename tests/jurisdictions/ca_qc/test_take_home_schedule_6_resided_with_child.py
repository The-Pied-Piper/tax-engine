"""Schedule 6 (5005-S6, 2025): whether the filer resided with their child, as the
real Quebec manifest parts wire it.

The form passes an under-19 filer who resided with their child. The
optional answer is a count, 1 for yes and 0 for no, checked by `ca/yes_or_no_count`, which
refuses a count above 1;
a request that gives none is read as 0 (see `end_to_end/test_schedule_6_under_19.py`
for the narrowed count). The manifest parts are loaded from the package; the header and the form's
export are made up here.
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
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

PARTS = (
    "schedule_6_resided_with_child_inputs.yaml",
    "schedule_6_resided_with_child.yaml",
)
ANSWER = "ca-qc/cwb_resided_with_child"
CHECKED = "ca-qc/cwb_resided_with_child_checked"
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent(f"""\
    form:
      name: ca-qc/schedule_6
      required: true
      exports:
        - {CHECKED}
    """)


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_input_part_declares_the_optional_answer_with_no_default() -> None:
    part = _part("schedule_6_resided_with_child_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-qc/schedule_6"}
    (declaration,) = part["inputs"]
    assert {key: declaration[key] for key in ("name", "required", "default")} == {
        "name": ANSWER,
        "required": False,
        "default": None,
    }


def test_the_line_part_is_one_yes_or_no_check_that_reads_a_blank_as_0() -> None:
    part = _part("schedule_6_resided_with_child.yaml")

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-qc/schedule_6"}
    (answer,) = part["capabilities"]
    assert answer["name"] == "ca/yes_or_no_count"
    assert answer["consumes"] == {"count": "ca-qc/cwb_resided_with_child"}
    assert answer["blank"] == {"count": "0"}
    assert answer["produces"] == {"output": "ca-qc/cwb_resided_with_child_checked"}


def _checked(take_home_service: TakeHomeService, answer: int | None = None) -> int:
    kinds = quebec_kinds()
    given = [] if answer is None else [Artifact(kinds.kind(ANSWER), answer)]
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-qc/schedule_6"]
    value = sheet.get(kinds.kind(CHECKED)).value
    assert isinstance(value, int)
    return value


@pytest.mark.parametrize(("answer", "expected"), [(None, 0), (0, 0), (1, 1)])
def test_a_blank_answer_is_read_as_0(
    take_home_service: TakeHomeService, answer: int | None, expected: int
) -> None:
    assert _checked(take_home_service, answer) == expected


def test_an_answer_above_1_is_refused(take_home_service: TakeHomeService) -> None:
    with pytest.raises(InputAboveBoundError):
        _checked(take_home_service, 2)


@pytest.mark.parametrize("identifier", [ANSWER, CHECKED])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)
