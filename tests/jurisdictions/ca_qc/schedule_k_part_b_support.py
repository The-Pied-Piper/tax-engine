"""Shared helpers of the Schedule K Part B, section 1, tests (lines 50 to 59, the twelve month
checks and boxes 60 to 62).

Revenu Quebec TP-1.D.K-V (2025-12), Part B, section 1: "check YES for each applicable situation and
check the month(s) for which the situation(s) applied to you (for at least one day). Do not check
the same month more than once." The form prints one Yes box per situation (lines 50 to 59) and one
shared "Month(s)" column, January to December.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import quebec_kinds

FORM = "ca-qc/tp1_schedule_k"
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)


BOX_PARTS = (
    "tp1_schedule_k_box_60.yaml",
    "tp1_schedule_k_box_61.yaml",
    "tp1_schedule_k_box_62.yaml",
)


MONTHS = (
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
)  # fmt: skip


def month_id(month: str) -> str:
    return f"ca-qc/schedule_k_month_{month}"


def group_plan_all_year() -> tuple[Artifact[int], ...]:
    """Line 50 answered yes and every month of the year checked: covered all year."""
    kinds = quebec_kinds()
    return (
        Artifact(kinds.kind("ca-qc/schedule_k_group_plan_covered_line_50"), 1),
        *(Artifact(kinds.kind(month_id(m)), 1) for m in MONTHS),
    )


def month_parts(months: tuple[str, ...]) -> tuple[str, ...]:
    """The real month input part, then the check part and the months part of each of `months`."""
    return (
        "tp1_schedule_k_months_input.yaml",
        *(f"tp1_schedule_k_month_{m}{suffix}.yaml" for m in months for suffix in ("", "_months")),
    )


def box_value(
    take_home_service: TakeHomeService,
    months: tuple[str, ...],
    box_parts: tuple[str, ...],
    box: str,
    checked: dict[str, int],
) -> Decimal:
    """The value of `box` (an identifier) from the real month input part, the check and months
    parts of each of `months`, the real `box_parts`, with `checked` the months answered (month to
    count)."""
    form_part = dedent(f"""\
        form:
          name: {FORM}
          required: true
          exports:
            - ca-qc/schedule_k_months_january_to_june_box_60
            - ca-qc/schedule_k_months_july_to_december_box_61
            - ca-qc/schedule_k_months_total_box_62
        capabilities: []
        """)
    given = tuple(Artifact(quebec_kinds().kind(month_id(m)), n) for m, n in checked.items())
    worksheets = take_home_service(HEADER, form_part, *month_parts(months), *box_parts).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, given)
    )
    (sheet,) = worksheets[FORM]
    value: Decimal = sheet.get(quebec_kinds().kind(box)).value
    return value
