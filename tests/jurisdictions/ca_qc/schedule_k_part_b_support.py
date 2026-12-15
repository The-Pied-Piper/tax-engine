"""Shared helpers of the Schedule K Part B, section 1, tests (lines 50 to 59, the twelve month
checks and boxes 60 to 62).

Revenu Quebec TP-1.D.K-V (2025-12), Part B, section 1: "check YES for each applicable situation and
check the month(s) for which the situation(s) applied to you (for at least one day). Do not check
the same month more than once." The form prints one Yes box per situation (lines 50 to 59) and one
shared "Month(s)" column, January to December.
"""

from __future__ import annotations

from decimal import Decimal

import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME, form_part
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import HEADER

# Boxes 60 to 62 and what box 62 reads besides boxes 60 and 61: the answers of lines 51 to 59 (the
# input part declares all nine, so each is checked) and the 12 months of line 85 (the printed 12),
# whose months line 59 enters.
BOX_PARTS = (
    "tp1_schedule_k_lines_51_to_59_input.yaml",
    *(f"tp1_schedule_k_line_{line}.yaml" for line in range(51, 60)),
    "tp1_schedule_k_line_85_months_in_year.yaml",
    "tp1_schedule_k_line_59_months.yaml",
    "tp1_schedule_k_box_60.yaml",
    "tp1_schedule_k_box_61.yaml",
    "tp1_schedule_k_box_62_months_checked.yaml",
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
    line_59: int | None = None,
) -> Decimal:
    """The value of `box` (an identifier) from the real month input part, the check and months
    parts of each of `months`, the real `box_parts`, with `checked` the months answered (month to
    count) and `line_59` the answer to line 59 (left out when None)."""
    # Lines 51 to 58 are checked but read by nothing here, so the form exports them.
    other_checks = tuple(
        yaml.safe_load((QUEBEC_PARTS / f"tp1_schedule_k_line_{line}.yaml").read_text("utf-8"))[
            "capabilities"
        ][0]["produces"]["output"]
        for line in range(51, 59)
    )
    exports = (
        *other_checks,
        "ca-qc/schedule_k_months_january_to_june_box_60",
        "ca-qc/schedule_k_months_july_to_december_box_61",
        "ca-qc/schedule_k_months_total_box_62",
    )
    given = [Artifact(quebec_kinds().kind(month_id(m)), n) for m, n in checked.items()]
    if line_59 is not None:
        given.append(
            Artifact(quebec_kinds().kind("ca-qc/schedule_k_other_situations_line_59"), line_59)
        )
    worksheets = take_home_service(
        HEADER, form_part(exports), *month_parts(months), *box_parts
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)))
    (sheet,) = worksheets[FORM_NAME]
    value: Decimal = sheet.get(quebec_kinds().kind(box)).value
    return value
