"""Quebec Schedule P (TP-1.D.P-V, 2025) Part E, section 2, column 1 "Work premium", line 74, as the
Quebec take-home manifest wires it.

Form text (Revenu Quebec TP-1.D-V (2025-12), Schedule P, Part E): "74: If you designated a child on
line 50, enter 30%. Otherwise, enter 11.6%." Two `core/rate_figure` steps read the two printed
rates (`ca-qc/work_premium_rate`, 11.6%, and `ca-qc/work_premium_rate_designated_child`, 30%) and
`core/choose_by_count` picks the 30% when the checked answer of line 50 is 1, else the 11.6%. The
answer does not depend on the salary.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
PARTS = ("schedule_p_line_50_inputs.yaml", "schedule_p_line_50.yaml", "schedule_p_line_74.yaml")
FORM = "ca-qc/schedule_p"
ANSWER = "ca-qc/schedule_p_designated_child_line_50"
CHECKED = "ca-qc/schedule_p_designated_child_checked_line_50"
RATE_WITHOUT = "ca-qc/schedule_p_work_premium_rate_no_designated_child"
RATE_WITH = "ca-qc/schedule_p_work_premium_rate_designated_child"
LINE_74 = "ca-qc/schedule_p_work_premium_rate_line_74"
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {LINE_74}
    capabilities: []
    """)


def _line_74(take_home_service: TakeHomeService, answer: int | None) -> Decimal:
    given: list[Artifact[Any]] = []
    if answer is not None:
        given.append(Artifact(quebec_kinds().kind(ANSWER), answer))
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    value = sheet.get(quebec_kinds().kind(LINE_74)).value
    assert isinstance(value, Decimal)
    return value


def test_the_part_is_two_rate_figures_and_a_choice_by_the_checked_answer() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PARTS[2]).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    steps = [
        {key: step.get(key) for key in ("name", "reference", "params", "consumes", "produces")}
        for step in part["capabilities"]
    ]
    assert steps == [
        {
            "name": "core/rate_figure",
            "reference": None,
            "params": {"rate": "ca-qc/work_premium_rate"},
            "consumes": None,
            "produces": {"output": RATE_WITHOUT},
        },
        {
            "name": "core/rate_figure",
            "reference": None,
            "params": {"rate": "ca-qc/work_premium_rate_designated_child"},
            "consumes": None,
            "produces": {"output": RATE_WITH},
        },
        {
            "name": "core/choose_by_count",
            "reference": "74",
            "params": None,
            "consumes": {"count": CHECKED, "when_none": RATE_WITHOUT, "when_any": RATE_WITH},
            "produces": {"output": LINE_74},
        },
    ]


@pytest.mark.parametrize(
    ("answer", "expected"),
    [(None, "0.116"), (0, "0.116"), (1, "0.3")],
)
def test_line_74_is_the_printed_rate_for_the_answer_of_line_50(
    take_home_service: TakeHomeService, answer: int | None, expected: str
) -> None:
    assert _line_74(take_home_service, answer) == D(expected)
