"""Shared helpers of the Schedule K Part C line tests (lines 77 to 84).

Part C reads line 48 of Part A and the spouse answer, which picks the table: "Individual without a
spouse on December 31" or "Individual with a spouse on December 31". Most tests give line 48 and
the spouse flag straight to the form (the form declares them as inputs), so a test can put line 48
on either side of every printed column edge: $5,000 or less is column A, more than $5,000 is column
B, and more than $14,669 (without a spouse) prints $766 on line 83. The salary
tests run the real Part A chain (see `schedule_k_support.py`) and the Part C `parts` under test.
Every figure below is hand-computed from the printed lines, not an official example.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca_qc.catalog import SCHEDULE_K_PREMIUM_INCOME_LINE_48
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import (
    FORM_NAME,
    SPOUSE_FLAG,
    SPOUSE_PARTS,
    form_part,
    schedule_k_sheet,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
PART_A = (
    *SPOUSE_PARTS,
    "tp1_schedule_k_line_36.yaml",
    "tp1_schedule_k_line_37.yaml",
    "tp1_schedule_k_line_40.yaml",
    "tp1_schedule_k_line_41_amounts.yaml",
    "tp1_schedule_k_line_41.yaml",
    "tp1_schedule_k_line_44_input.yaml",
    "tp1_schedule_k_line_44_amounts.yaml",
    "tp1_schedule_k_line_44.yaml",
    "tp1_schedule_k_line_42_amounts.yaml",
    "tp1_schedule_k_line_42.yaml",
    "tp1_schedule_k_line_46.yaml",
    "tp1_schedule_k_line_48.yaml",
)
PART_C = (
    "tp1_schedule_k_line_78_with_spouse.yaml",
    "tp1_schedule_k_line_78.yaml",
    "tp1_schedule_k_line_79.yaml",
    "tp1_schedule_k_line_80_with_spouse.yaml",
    "tp1_schedule_k_line_80.yaml",
    "tp1_schedule_k_line_81.yaml",
    "tp1_schedule_k_line_82_with_spouse.yaml",
    "tp1_schedule_k_line_82.yaml",
    "tp1_schedule_k_line_83.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    """)
# Line 48 and the spouse flag are inputs of the Schedule K form (the form that reads them), declared
# beside its exports.
LINE_48_INPUT = dedent("""\
    inputs:
      - name: ca-qc/schedule_k_premium_income_line_48
        required: true
      - name: ca-qc/schedule_k_spouse_on_december_31
        required: true
    """)

# Printed lines 78 to 83 for a line 48 given straight to Part C: line 48 -> (78, 79, 80, 81, 82,
# 83). Column A holds $5,000 or less, column B more than $5,000; line 83 is capped at $766.
COLUMNS = {
    "0.00": ("0.00", "0.00", "0.0784", "0.00", "0.00", "0.00"),
    "5000.00": ("0.00", "5000.00", "0.0784", "392.00", "0.00", "392.00"),
    "5000.01": ("5000.00", "0.01", "0.1176", "0.00", "392.00", "392.00"),
    "8000.00": ("5000.00", "3000.00", "0.1176", "352.80", "392.00", "744.80"),
    "14669.00": ("5000.00", "9669.00", "0.1176", "1137.07", "392.00", "766.00"),
    "20000.00": ("5000.00", "15000.00", "0.1176", "1764.00", "392.00", "766.00"),
}
# The same lines for the three salaries, where line 48 is 0.00, 48,025.00 and 177,616.00.
SALARY_COLUMNS = {
    "20000": ("0.00", "0.00", "0.0784", "0.00", "0.00", "0.00"),
    "70000": ("5000.00", "43025.00", "0.1176", "5059.74", "392.00", "766.00"),
    "200000": ("5000.00", "172616.00", "0.1176", "20299.64", "392.00", "766.00"),
}
# The same lines for a filer with a spouse, from the table "Individual with a spouse on December
# 31": column A 3.93% and 0.00, column B 5.89% and 196.50, both from the same lower bounds. Line 81
# is line 79 times line 80 to the cent (3,000.00 x 5.89% = 176.70; 5,000.00 x 3.93% = 196.50).
WITH_SPOUSE_COLUMNS = {
    "5000.00": ("0.00", "5000.00", "0.0393", "196.50", "0.00", "196.50"),
    "8000.00": ("5000.00", "3000.00", "0.0589", "176.70", "196.50", "373.20"),
}
INDEX = {"78": 0, "79": 1, "80": 2, "81": 3, "82": 4, "83": 5}


def part_c(
    take_home_service: TakeHomeService,
    line_48: str,
    export: str,
    parts: tuple[str, ...],
    spouse: int = 0,
) -> Worksheet:
    """The Schedule K worksheet of `parts` for a line 48 and a spouse flag (0 or 1) given straight
    to Part C."""
    (sheet,) = take_home_service(HEADER, form_part(export) + LINE_48_INPUT, *parts).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-QC"),
            2025,
            (
                Artifact(SCHEDULE_K_PREMIUM_INCOME_LINE_48, D(line_48)),
                Artifact(quebec_kinds().kind(SPOUSE_FLAG), spouse),
            ),
        )
    )[FORM_NAME]
    return sheet


def salary_sheet(
    take_home_service: TakeHomeService, salary: str, export: str, parts: tuple[str, ...]
) -> Worksheet:
    """The Schedule K worksheet of Part A and the Part C `parts`, run from a salary."""
    return schedule_k_sheet(take_home_service, salary, export, PART_A + parts)
