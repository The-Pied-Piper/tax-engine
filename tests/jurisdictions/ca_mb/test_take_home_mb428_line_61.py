"""MB428 (2025) line 61, the Manitoba non-refundable tax credits from line 57, real parts.

Form text (Form MB428, CRA 5007-c):
"Line 61: Manitoba non-refundable tax credits from line 57 ^" (Part C, the credits). Line 61 is a
copy of line 57, which sits on the other form `ca-mb/mb428_credits_part_2` (lines 41 to 57), so its
one step is a `core/record_total` over that form's line 57 export, read as a record list (another
form reads an export only as a record list). There is one table, so there is no choice between two
lines and no blank.

The test composes the T1 employment income form, the real Schedule 8, T2204 and T1 taxable income
parts, the real parts of Worksheet MB428 lines 1 to 9, Schedule MB428-A lines 1 to 12, MB428 lines
9, 18, 19, 21, 28, 29, 33 and 36 of `ca-mb/mb428_credits` and lines 41, 42 and 51 of
`ca-mb/mb428_credits_part_2`, the line 31, line 50 and line 56 input parts, the real
`mb428_credits_line_53.yaml` and `mb428_credits_line_57.yaml`, and the new `mb428_line_61.yaml`, and
types in only the salary. The header and the form declarations are made up here: the first part of
the credits form exports lines 13, 16 and 36, the second part only line 57, and `ca-mb/mb428`
exports only line 61. The figures are line 57 as the engine produces it with line 56 blank (the line
57 test, hand-computed from the printed forms, not a CRA example): 1,883.15 / 1,858.10 / 2,176.12 /
2,183.07.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.trace import RecordTotalLine
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_mb.mb428_a_support import (
    MB428_S2_FORM,
    MB479_COUNTS_FORM,
    SCHEDULE_PARTS,
)
from tests.jurisdictions.ca_mb.support import (
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb428_line_61.yaml"
LINE_57_PART = MB_PARTS / "mb428_credits_line_57.yaml"
LINE_53_PART = MB_PARTS / "mb428_credits_line_53.yaml"
LINE_56_PARTS = tuple(
    MB_PARTS / name
    for name in (
        "mb428_credits_line_54.yaml",
        "mb428_credits_line_55.yaml",
        "mb428_credits_line_56.yaml",
    )
)
FORM_NAME = "ca-mb/mb428"
CREDITS_FORM_NAME = "ca-mb/mb428_credits"
CREDITS_PART_2_FORM_NAME = "ca-mb/mb428_credits_part_2"
LINE_57 = "ca-mb/mb428_non_refundable_credits_line_57"
IDENTIFIER = "ca-mb/mb428_non_refundable_credits_line_61"
TITLE = "Manitoba non-refundable tax credits"
CREDIT_PARTS = (
    "mb428_credits_line_9.yaml",
    "mb428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "mb428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "mb428_credits_line_10.yaml",
    "mb428_credits_line_19.yaml",
    "mb428_credits_line_21.yaml",
    "mb428_credits_line_28.yaml",
    "mb428_credits_line_18.yaml",
    "mb428_credits_line_11.yaml",
    "mb428_credits_line_12.yaml",
    "mb428_credits_line_13.yaml",
    "mb428_credits_line_14.yaml",
    "mb428_credits_line_15.yaml",
    "mb428_credits_line_16.yaml",
    "mb428_credits_line_29.yaml",
    "mb428_credits_line_31_input.yaml",
    "mb428_credits_line_31.yaml",
    "mb428_credits_line_33.yaml",
    "mb428_credits_line_36.yaml",
    "mb428_credits_line_41.yaml",
    "mb428_credits_line_42.yaml",
    "mb428_credits_line_40.yaml",
    "mb428_credits_line_43.yaml",
    "mb428_credits_line_44.yaml",
    "mb428_credits_line_46.yaml",
    "mb428_credits_line_47.yaml",
    "mb428_credits_line_48.yaml",
    "worksheet_mb428_other_dependants.yaml",
    "worksheet_mb428_other_dependants_inputs.yaml",
    "worksheet_mb428_other_dependants_line_3.yaml",
    "worksheet_mb428_other_dependants_total.yaml",
    "mb428_credits_line_49.yaml",
    "mb428_credits_line_50.yaml",
    "mb428_credits_line_51.yaml",
)
WORKSHEET_PARTS = (
    "worksheet_mb428_line_1.yaml",
    "worksheet_mb428_line_2.yaml",
    "worksheet_mb428_line_3.yaml",
    "worksheet_mb428_line_4.yaml",
    "worksheet_mb428_line_5.yaml",
    "worksheet_mb428_line_6.yaml",
    "worksheet_mb428_line_7.yaml",
    "worksheet_mb428_line_8.yaml",
    "worksheet_mb428_line_9.yaml",
)
# The real federal parts the T1 taxable-income form needs, beside the salary and the worksheet.
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
WORKSHEET_FORM = dedent("""\
    form:
      name: ca-mb/worksheet_mb428
      required: true
      exports:
        - ca-mb/worksheet_mb428_line_1
        - ca-mb/worksheet_mb428_line_2
        - ca-mb/worksheet_mb428_line_3
        - ca-mb/worksheet_mb428_line_4
        - ca-mb/worksheet_mb428_line_5
        - ca-mb/worksheet_mb428_line_6
        - ca-mb/worksheet_mb428_line_7
        - ca-mb/worksheet_mb428_line_8
        - ca-mb/worksheet_mb428_basic_personal_amount_line_9
    capabilities: []
    """)
SCHEDULE_FORM = dedent("""\
    form:
      name: ca-mb/mb428_a
      required: true
      exports:
        - ca-mb/mb428_a_family_tax_benefit_line_12
    capabilities: []
    """)
# The MB428 credits declaration, test-local: lines 1 to 56 are composed, so it exports only line 57.
CREDITS_FORM = dedent(f"""\
    form:
      name: {CREDITS_FORM_NAME}
      required: true
      exports:
        - ca-mb/mb428_spouse_amount_line_13
        - ca-mb/mb428_eligible_dependant_amount_line_16
        - ca-mb/mb428_credits_subtotal_line_36
        - ca-mb/mb428_amounts_transferred_from_spouse_line_40
    capabilities: []
    """)
# The second part of the form, test-local: lines 41 to 57 are composed, so it exports only line 57.
CREDITS_PART_2_FORM = dedent(f"""\
    form:
      name: {CREDITS_PART_2_FORM_NAME}
      required: true
      exports:
        - {LINE_57}
    capabilities: []
    """)
# The MB428 declaration, test-local: only line 61 is composed, so it exports only that.
FORM = dedent(f"""\
    form:
      name: {FORM_NAME}
      required: true
      exports:
        - {IDENTIFIER}
    capabilities: []
    """)

# salary, line 61: the same as line 57 with line 56 blank.
CASES = [
    ("10000", "1883.15"),
    ("200000", "2183.07"),
]


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_5")
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_9")
    yield from form_parts("t2204")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    for name in WORKSHEET_PARTS:
        yield MB_PARTS / name
    for name in SCHEDULE_PARTS:
        yield MB_PARTS / name
    for name in CREDIT_PARTS:
        yield MB_PARTS / name
    yield LINE_53_PART
    yield from LINE_56_PARTS
    yield LINE_57_PART
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, form declarations and the
    real part files, every other namespace being the Manitoba package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(WORKSHEET_FORM, encoding="utf-8")
    (folder / "02_schedule_form.yaml").write_text(SCHEDULE_FORM, encoding="utf-8")
    (folder / "03_credits_form.yaml").write_text(CREDITS_FORM, encoding="utf-8")
    (folder / "03_credits_part_2_form.yaml").write_text(CREDITS_PART_2_FORM, encoding="utf-8")
    (folder / "03_mb479_counts_form.yaml").write_text(MB479_COUNTS_FORM, encoding="utf-8")
    (folder / "03_mb428_s2_form.yaml").write_text(MB428_S2_FORM, encoding="utf-8")
    (folder / "04_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=5):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _sheet(tmp_path: Path, form: str, salary: str) -> Worksheet:
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-MB"), 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),)
        )
    )
    (sheet,) = worksheets[form]
    return sheet


def _line(sheet: Worksheet, identifier: str) -> Decimal:
    return D(sheet.get(manitoba_kinds().kind(identifier)).value)


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_61_is_line_57_read_across_the_forms(
    tmp_path: Path, salary: str, expected: str
) -> None:
    line_57 = _line(_sheet(tmp_path, CREDITS_PART_2_FORM_NAME, salary), LINE_57)
    line_61 = _line(_sheet(tmp_path / "other", FORM_NAME, salary), IDENTIFIER)

    assert line_57 == line_61 == D(expected)
    assert str(line_61) == expected


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_the_trace_totals_the_one_line_57_record(
    tmp_path: Path, salary: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, FORM_NAME, salary)
    kind = manitoba_kinds().kind(IDENTIFIER)

    (line,) = [t for t in sheet.trace if isinstance(t, RecordTotalLine) and t.output == kind]
    assert line.amounts == (D(expected),)
    assert line.total == D(expected)


def test_the_trace_row_prints_line_57_and_the_total_and_no_blank_row(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, FORM_NAME, "70000")
    kind = manitoba_kinds().kind(IDENTIFIER)

    (line,) = [t for t in sheet.trace if isinstance(t, RecordTotalLine) and t.output == kind]
    row = EnglishTraceRenderer().render(line, sheet)
    assert row == "Line 57 (CA$2176.12) gives CA$2176.12."
    rows = EnglishTraceRenderer().render_all(sheet.trace, sheet)
    assert not any("left blank, taken as" in each.lower() for each in rows)


def test_the_sheet_prints_the_title_and_the_reference_of_line_61(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, FORM_NAME, "70000")
    label = manitoba_kinds().kind(IDENTIFIER).label

    assert sheet.title(label) == TITLE
    assert sheet.reference(label) == "61"


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_titled_record_total_over_the_credits_form_line_57_export() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert list(step) == ["name", "title", "reference", "unit", "consumes", "produces"]
    assert step == {
        "name": "core/record_total",
        "title": TITLE,
        "reference": "61",
        "unit": "ca/cad",
        "consumes": {"records": "ca-mb/mb428_credits_part_2.mb428_non_refundable_credits_line_57"},
        "produces": {"output": IDENTIFIER},
    }


def test_line_61_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = manitoba_kinds()

    assert IDENTIFIER in kinds.identifiers()
    kind = kinds.kind(IDENTIFIER)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is mb_catalog.MB428_NON_REFUNDABLE_CREDITS_LINE_61
