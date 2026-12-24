"""Shared helpers of the Schedule K Part C line tests for lines 85 to 98.

Lines 85 to 98 read line 83 of Part C (line 84 is a copy of it) and boxes 60 to 62 of Part B;
lines 92 to 97 (the spouse's premium, line 91 being a copy of line 83) read line 83 and boxes 74 to
76 of Part B, section 2, and line 97 reads the answer to "If you wish to pay your spouse's premium"
and the spouse answer. Most tests give those figures straight to the form (the form takes them as
inputs), so a test can pick the months without going through lines 50 and 64. The salary tests run
the real Part A, Part B and Part C chains from a salary, for the default answer to line 50 (not
covered) and for the answer yes (covered). Every figure below is hand-computed from the printed
lines, not an official example.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent
from typing import Any

import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca_qc.catalog import (
    SCHEDULE_K_COLUMN_PREMIUM_LINE_83,
    SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60,
    SCHEDULE_K_MONTHS_JULY_TO_DECEMBER_BOX_61,
    SCHEDULE_K_MONTHS_TOTAL_BOX_62,
)
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS, group_plan_all_year
from tests.jurisdictions.ca_qc.schedule_k_part_c_support import PART_A, PART_C
from tests.jurisdictions.ca_qc.schedule_k_support import (
    FORM_NAME,
    SPOUSE_FLAG,
    form_part,
    schedule_k_sheet,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
PART_B = (
    "tp1_schedule_k_line_50_input.yaml",
    "tp1_schedule_k_line_50.yaml",
    "tp1_schedule_k_lines_51_to_59_input.yaml",
    *(f"tp1_schedule_k_line_{line}.yaml" for line in range(51, 60)),
    "tp1_schedule_k_months_input.yaml",
    *(f"tp1_schedule_k_month_{month}.yaml" for month in MONTHS),
    *(f"tp1_schedule_k_month_{month}_months.yaml" for month in MONTHS),
    "tp1_schedule_k_box_60.yaml",
    "tp1_schedule_k_box_61.yaml",
    "tp1_schedule_k_line_59_months.yaml",
    "tp1_schedule_k_box_62_months_checked.yaml",
    "tp1_schedule_k_box_62_months_entered.yaml",
    "tp1_schedule_k_months_and_situations_agree.yaml",
    "tp1_schedule_k_months_and_situations_check.yaml",
    "tp1_schedule_k_box_62.yaml",
)
# Part B, section 2, the spouse's months: line 64 (the spouse's group plan answer) and boxes 74 to
# 76. A chain that reads box 76 (line 92) takes these parts too.
PART_B2 = (
    "tp1_schedule_k_line_64_input.yaml",
    "tp1_schedule_k_line_64.yaml",
    "tp1_schedule_k_lines_65_to_73_input.yaml",
    *(f"tp1_schedule_k_line_{line}.yaml" for line in range(65, 74)),
    "tp1_schedule_k_spouse_months_input.yaml",
    *(f"tp1_schedule_k_spouse_month_{month}.yaml" for month in MONTHS),
    *(f"tp1_schedule_k_spouse_month_{month}_months.yaml" for month in MONTHS),
    "tp1_schedule_k_box_74.yaml",
    "tp1_schedule_k_box_75.yaml",
    "tp1_schedule_k_line_73_months.yaml",
    "tp1_schedule_k_box_76_months_checked.yaml",
    "tp1_schedule_k_box_76_months_entered.yaml",
    "tp1_schedule_k_spouse_months_and_situations_agree.yaml",
    "tp1_schedule_k_spouse_months_and_situations_check.yaml",
    "tp1_schedule_k_box_76.yaml",
)
# The Part C lines 85 to 98 in form order; a test takes the first parts up to the line it checks.
PART_D = (
    "tp1_schedule_k_line_85_months_in_year.yaml",
    "tp1_schedule_k_line_85.yaml",
    "tp1_schedule_k_line_86.yaml",
    "tp1_schedule_k_line_87.yaml",
    "tp1_schedule_k_line_88_box_60_amount.yaml",
    "tp1_schedule_k_line_88_box_60.yaml",
    "tp1_schedule_k_line_88_box_61_amount.yaml",
    "tp1_schedule_k_line_88_box_61.yaml",
    "tp1_schedule_k_line_88.yaml",
    "tp1_schedule_k_line_89.yaml",
    "tp1_schedule_k_line_90.yaml",
    "tp1_schedule_k_line_92.yaml",
    "tp1_schedule_k_line_93.yaml",
    "tp1_schedule_k_line_94.yaml",
    "tp1_schedule_k_line_95_box_74_amount.yaml",
    "tp1_schedule_k_line_95_box_74.yaml",
    "tp1_schedule_k_line_95_box_75_amount.yaml",
    "tp1_schedule_k_line_95_box_75.yaml",
    "tp1_schedule_k_line_95.yaml",
    "tp1_schedule_k_line_96.yaml",
    "tp1_schedule_k_pays_spouse_premium_input.yaml",
    "tp1_schedule_k_pays_spouse_premium.yaml",
    "tp1_schedule_k_line_97.yaml",
    "tp1_schedule_k_line_98.yaml",
)
SPOUSE_MONTHS = (
    "ca-qc/schedule_k_spouse_months_january_to_june_box_74",
    "ca-qc/schedule_k_spouse_months_july_to_december_box_75",
    "ca-qc/schedule_k_spouse_months_total_box_76",
)
# The optional answer "If you wish to pay your spouse's premium", a count of 1 for yes and 0 for no,
# declared by `tp1_schedule_k_pays_spouse_premium_input.yaml` and checked by
# `tp1_schedule_k_pays_spouse_premium.yaml`.
PAYS_SPOUSE_PREMIUM = "ca-qc/schedule_k_pays_spouse_premium"
LINE_64 = "ca-qc/schedule_k_spouse_group_plan_covered_line_64"
# The kinds a test gives straight to the form, by identifier (looked up when read, so a kind that
# does not exist yet fails only the test that reads it).
INPUTS = (
    SCHEDULE_K_COLUMN_PREMIUM_LINE_83.identifier,
    SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60.identifier,
    SCHEDULE_K_MONTHS_JULY_TO_DECEMBER_BOX_61.identifier,
    SCHEDULE_K_MONTHS_TOTAL_BOX_62.identifier,
    *SPOUSE_MONTHS,
    SPOUSE_FLAG,
)


def _steps(parts: tuple[str, ...]) -> list[dict[str, Any]]:
    """The capability steps of the real Schedule K part files `parts`; a part of another form (the
    T1 birth year parts that give the spouse answer) exports its own outputs."""
    steps: list[dict[str, Any]] = []
    for part in parts:
        declared = yaml.safe_load((QUEBEC_PARTS / part).read_text("utf-8"))
        if declared["form"]["name"] != FORM_NAME:
            continue
        steps.extend(declared.get("capabilities") or [])
    return steps


def consumed(parts: tuple[str, ...]) -> set[str]:
    """The kinds a step of the real `parts` reads."""
    found: set[str] = set()
    for step in _steps(parts):
        for value in (step.get("consumes") or {}).values():
            found.update(value if isinstance(value, list) else [value])
    return found


def unconsumed(parts: tuple[str, ...]) -> tuple[str, ...]:
    """The kinds the real `parts` produce that no step of `parts` consumes: what a test form must
    export for the composition to be valid."""
    read = consumed(parts)
    return tuple(
        step["produces"]["output"]
        for step in _steps(parts)
        if step["produces"]["output"] not in read
    )


def header() -> str:
    """A test header: the default form exports nothing, so the form under test owns every line."""
    return dedent("""\
        jurisdiction: CA-QC
        version: 1
        valid_from_tax_year: 2025
        outputs: []
        """)


def form_declaration(parts: tuple[str, ...]) -> str:
    """The test form of Schedule K: its exports and the line 83 and boxes 60 to 62 inputs, which
    belong to the form that reads them."""
    read = consumed(parts)
    inputs = "".join(f"  - name: {name}\n    required: true\n" for name in INPUTS if name in read)
    return form_part(unconsumed(parts)) + ("inputs:\n" + inputs if inputs else "")


# Printed lines 85 to 98 for a line 83, box 60 and box 61 given straight to the form (box 62 is
# their sum): (line 83, box 60, box 61) -> (85, 86, product of box 60, product of box 61, 88, 89,
# 90, 98). Line 85 is line 83 (line 84) times box 62 over 12, rounded once half-up to the cent.
# The products are box 60 times $62.00 and box 61 times $63.83. Line 90 is the lesser of lines 86
# and 89; line 98 is line 90 with a spouse premium of 0.
COLUMNS = {
    ("0.00", "0", "0"): ("0.00", "0.00", "0.00", "0.00", "0.00", "755.00", "0.00", "0.00"),
    ("766.00", "0", "0"): ("0.00", "766.00", "0.00", "0.00", "0.00", "755.00", "755.00", "755.00"),
    ("766.00", "6", "0"): (
        "383.00",
        "383.00",
        "372.00",
        "0.00",
        "372.00",
        "383.00",
        "383.00",
        "383.00",
    ),
    ("766.00", "6", "6"): ("766.00", "0.00", "372.00", "382.98", "754.98", "0.02", "0.00", "0.00"),
    ("392.00", "2", "1"): (
        "98.00",
        "294.00",
        "124.00",
        "63.83",
        "187.83",
        "567.17",
        "294.00",
        "294.00",
    ),
    ("744.80", "3", "2"): (
        "310.33",
        "434.47",
        "186.00",
        "127.66",
        "313.66",
        "441.34",
        "434.47",
        "434.47",
    ),
    ("766.00", "1", "0"): (
        "63.83",
        "702.17",
        "62.00",
        "0.00",
        "62.00",
        "693.00",
        "693.00",
        "693.00",
    ),
    ("0.01", "3", "3"): ("0.01", "0.00", "186.00", "191.49", "377.49", "377.51", "0.00", "0.00"),
}
# The same lines for the three salaries, by the answer to line 50: line 83 is 0.00, 766.00 and
# 766.00; the default answer (not covered, no months) and the answer yes (covered, 12 months).
SALARY_COLUMNS = {
    ("20000", "default"): ("0.00", "0.00", "0.00", "0.00", "0.00", "755.00", "0.00", "0.00"),
    ("20000", "yes"): ("0.00", "0.00", "372.00", "382.98", "754.98", "0.02", "0.00", "0.00"),
    ("70000", "default"): (
        "0.00",
        "766.00",
        "0.00",
        "0.00",
        "0.00",
        "755.00",
        "755.00",
        "755.00",
    ),
    ("70000", "yes"): ("766.00", "0.00", "372.00", "382.98", "754.98", "0.02", "0.00", "0.00"),
    ("200000", "default"): (
        "0.00",
        "766.00",
        "0.00",
        "0.00",
        "0.00",
        "755.00",
        "755.00",
        "755.00",
    ),
    ("200000", "yes"): ("766.00", "0.00", "372.00", "382.98", "754.98", "0.02", "0.00", "0.00"),
}
INDEX = {"85": 0, "86": 1, "p60": 2, "p61": 3, "88": 4, "89": 5, "90": 6, "98": 7}
# Printed lines 92 to 97 for a spouse who chose to pay, with a spouse on December 31, for a line 83
# and the spouse's boxes 74 and 75 given straight to the form (box 76 is their sum): (line 83,
# box 74, box 75) -> (92, 93, product of box 74, product of box 75, 95, 96, 97). Line 91 is line 83;
# line 92 is line 91 times box 76 over 12, rounded once half-up to the cent; line 93 is line 91
# less line 92; line 94 is the printed 755.00; the products are box 74 times $62.00 and box 75
# times $63.83; line 96 is line 94 less line 95; line 97 is the lesser of lines 93 and 96.
SPOUSE_COLUMNS = {
    ("42.25", "0", "0"): ("0.00", "42.25", "0.00", "0.00", "0.00", "755.00", "42.25"),
    ("766.00", "6", "6"): ("766.00", "0.00", "372.00", "382.98", "754.98", "0.02", "0.00"),
    ("744.80", "3", "2"): (
        "310.33",
        "434.47",
        "186.00",
        "127.66",
        "313.66",
        "441.34",
        "434.47",
    ),
    ("766.00", "1", "0"): ("63.83", "702.17", "62.00", "0.00", "62.00", "693.00", "693.00"),
}
SPOUSE_INDEX = {"92": 0, "93": 1, "p74": 2, "p75": 3, "95": 4, "96": 5, "97": 6}


def part_d(
    take_home_service: TakeHomeService,
    key: tuple[str, str, str],
    parts: tuple[str, ...],
    *,
    spouse_months: tuple[str, str] = ("0", "0"),
    spouse: int = 0,
    pays: int = 0,
) -> Worksheet:
    """The Schedule K worksheet of `parts` for a line 83 and boxes 60 and 61 given straight in,
    and, for the parts that read them, the spouse's boxes 74 and 75 (`spouse_months`), the spouse
    answer and the answer to "pay your spouse's premium"."""
    line_84, box_60, box_61 = key
    box_74, box_75 = spouse_months
    values: dict[str, Decimal | int] = {
        SCHEDULE_K_COLUMN_PREMIUM_LINE_83.identifier: D(line_84),
        SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60.identifier: D(box_60),
        SCHEDULE_K_MONTHS_JULY_TO_DECEMBER_BOX_61.identifier: D(box_61),
        SCHEDULE_K_MONTHS_TOTAL_BOX_62.identifier: D(box_60) + D(box_61),
        SPOUSE_MONTHS[0]: D(box_74),
        SPOUSE_MONTHS[1]: D(box_75),
        SPOUSE_MONTHS[2]: D(box_74) + D(box_75),
        SPOUSE_FLAG: spouse,
    }
    read = consumed(parts)
    given = [Artifact(quebec_kinds().kind(name), values[name]) for name in INPUTS if name in read]
    if PAYS_SPOUSE_PREMIUM in read:
        given.append(Artifact(quebec_kinds().kind(PAYS_SPOUSE_PREMIUM), pays))
    (sheet,) = take_home_service(header(), form_declaration(parts), *parts).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(given)),
    )[FORM_NAME]
    return sheet


def salary_sheet(
    take_home_service: TakeHomeService,
    salary: str,
    answer: str,
    parts: tuple[str, ...],
    *extra: tuple[AmountKind | CountKind, str],
) -> Worksheet:
    """The Schedule K worksheet of Parts A and B, Part C to line 83 and the Part D `parts`, run
    from a salary; `answer` is "default" (line 50 left out) or "yes"; `extra` gives optional
    inputs. Part B, section 2, is added when `parts` read box 76."""
    given: list[tuple[AmountKind | CountKind, str]] = []
    if answer == "yes":
        # Covered, and every month checked (the form no longer reads line 50 as the whole year).
        for artifact in group_plan_all_year():
            assert isinstance(artifact.kind, CountKind)
            given.append((artifact.kind, str(artifact.value)))
    given.extend(extra)
    section_2 = PART_B2 if SPOUSE_MONTHS[2] in consumed(parts) else ()
    # Line 59's months read the printed 12 of line 85, the first Part D part.
    months_in_year = () if PART_D[0] in parts else (PART_D[0],)
    chain = PART_A + PART_B + months_in_year + section_2 + PART_C + parts
    return schedule_k_sheet(take_home_service, salary, unconsumed(chain), chain, *given)


def spouse_part_d(
    take_home_service: TakeHomeService,
    key: tuple[str, str, str],
    parts: tuple[str, ...],
    *,
    spouse: int = 1,
    pays: int = 1,
) -> Worksheet:
    """The Schedule K worksheet of `parts` for a line 83 and the spouse's boxes 74 and 75 given
    straight in (`key`, as in `SPOUSE_COLUMNS`), for a filer with a spouse who chose to pay."""
    line_83, box_74, box_75 = key
    return part_d(
        take_home_service,
        (line_83, "0", "0"),
        parts,
        spouse_months=(box_74, box_75),
        spouse=spouse,
        pays=pays,
    )
