"""AB428 (2025) line 43, add lines 39 to 42, from the salary alone, real parts.

Form text (Form AB428, CRA 5009-c-25e.txt, read 2026-11-12): "Line 43: Add lines 39 to 42. = ^".
Line 42 (Schedule AB(S2) line 11, 0 without spouse figures) is added too; line 40, "Interest paid
on your student loans", is a record total of the T1 export (0 for a salary-only filer); line 41,
"Your unused tuition and education amounts (attach Schedule AB(S11))", is an optional input, blank
for a salary-only filer. Line 43 is one core/sum
over line 39, line 40 and the rounded line 41 (`ca-ab/ab428_unused_tuition_rounded_line_41`,
the line 41 step's output), as Ontario line 44 is; neither is ever blank, so line 43 has no
blank rule.

The test composes the T1 employment income form, the real Schedule 8 and T2204 parts, the real
line 16, line 25, line 27, line 29, line 32, line 33, line 36 and line 39 parts, the line 34
inputs part, the line 40 part, the line 41 input part, the line 41 step part and the new
`ab428_credits_line_43.yaml`, and types in only the salary (and, in one test, line 41). The form
declaration is made up here, exporting only line 43. The figures are hand-computed from the
printed forms (not a CRA example): line 39 is 23,467.75, 26,692.23 and 26,756.58 at the two
salaries, plus line 41 of 0 when blank.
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
import tax_engine.jurisdictions.ca_ab
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ab.catalog import (
    AB428_CREDITS_SUBTOTAL_LINE_43,
    AB428_UNUSED_TUITION_LINE_41,
)
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_ab.support import (
    alberta_capabilities,
    alberta_kinds,
    alberta_packages,
    alberta_parameter_parsers,
    alberta_units,
)
from tests.kinds import non_negative

D = Decimal
ALBERTA_PARTS = Path(tax_engine.jurisdictions.ca_ab.__file__).parent / "manifests" / "2025"
LINE_PART = ALBERTA_PARTS / "ab428_credits_line_43.yaml"
IDENTIFIER = "ca-ab/ab428_credits_subtotal_line_43"

HEADER = dedent("""\
    jurisdiction: CA-AB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-ab/ab428_credits
      required: true
      exports:
        - ca-ab/ab428_credits_subtotal_line_43
    capabilities: []
    """)

# salary, line 43: line 39 (23,467.75 and 26,756.58, as the line 39 test pins) plus line
# 41 and line 40, both 0 when not given; line 42 is not built.
CASES = [("20000", "23467.75"), ("200000", "26756.58")]


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_5")
    yield from form_parts("schedule_8")
    yield from form_parts("t2204")
    yield from form_parts(
        "t1_employment_income", "t1_taxable_income", "t1_lines_copied_by_provinces"
    )
    yield ALBERTA_PARTS / "ab428_line_16.yaml"
    yield ALBERTA_PARTS / "ab428_line_17_worksheet_lines_1_to_3.yaml"
    yield ALBERTA_PARTS / "ab428_line_17_worksheet_lines_4_to_7.yaml"
    yield ALBERTA_PARTS / "ab428_line_17.yaml"
    yield ALBERTA_PARTS / "ab428_line_18.yaml"
    yield ALBERTA_PARTS / "ab428_line_19.yaml"
    yield ALBERTA_PARTS / "ab428_line_20.yaml"
    yield ALBERTA_PARTS / "ab428_line_21.yaml"
    yield ALBERTA_PARTS / "ab428_line_22.yaml"
    yield ALBERTA_PARTS / "ab428_line_23.yaml"
    yield ALBERTA_PARTS / "ab428_line_23_claim_check.yaml"
    yield ALBERTA_PARTS / "ab428_line_25.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_27.yaml"
    yield ALBERTA_PARTS / "ab428_line_29.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_32.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_33.yaml"
    yield ALBERTA_PARTS / "ab428_pension_income_amount_maximum.yaml"
    yield ALBERTA_PARTS / "ab428_line_34_inputs.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_34.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_36.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_39.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_40.yaml"
    yield ALBERTA_PARTS / "ab428_line_41_input.yaml"
    yield ALBERTA_PARTS / "ab428_credits_line_41.yaml"
    yield from sorted(ALBERTA_PARTS.glob("schedule_ab_s2*.yaml"))
    yield ALBERTA_PARTS / "ab428_credits_line_42.yaml"
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Alberta manifest of a test header, a form declaration and the
    real part files, every other namespace being the Alberta package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, found in enumerate(dict.fromkeys(_part_files()), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**alberta_packages().roots(), Namespace("ca-ab"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, alberta_kinds(), alberta_units()),
        YamlParameterSource(
            alberta_packages().roots(), alberta_parameter_parsers(), alberta_units()
        ),
        alberta_capabilities(),
    )


def _sheet(tmp_path: Path, salary: str, *extra: Artifact[Decimal]) -> Worksheet:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary)), *extra]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ab/ab428_credits"]
    return sheet


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_43_is_line_39_when_line_41_is_blank(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert _sheet(tmp_path, salary).get(AB428_CREDITS_SUBTOTAL_LINE_43).value == D(expected)


def test_line_43_adds_line_41_when_it_is_given(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000", Artifact(AB428_UNUSED_TUITION_LINE_41, D("1500.00")))

    assert sheet.get(AB428_CREDITS_SUBTOTAL_LINE_43).value == D("28192.23")


def test_line_43_adds_line_41_rounded_to_the_cent(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000", Artifact(AB428_UNUSED_TUITION_LINE_41, D("100.005")))

    assert sheet.get(AB428_CREDITS_SUBTOTAL_LINE_43).value == D("26792.24")


def test_line_43_adds_line_40_the_student_loan_interest(tmp_path: Path) -> None:
    # T1 line 31900 is asked once as `ca/student_loan_interest`, and line 40 is that amount.
    kind = artifact_kinds().kind("ca/student_loan_interest")
    assert isinstance(kind, AmountKind)
    sheet = _sheet(tmp_path, "70000", Artifact(kind, D("500.00")))

    assert sheet.get(AB428_CREDITS_SUBTOTAL_LINE_43).value == D("27192.23")


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_has_one_sum_step_like_ontario_line_44() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-ab/ab428_credits"}
    (step,) = part["capabilities"]
    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "43",
        "unit": "ca/cad",
        "params": {"rounding": "ca-ab/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-ab/ab428_credits_subtotal_line_39",
                "ca-ab/ab428_student_loan_interest_line_40",
                "ca-ab/ab428_unused_tuition_rounded_line_41",
                "ca-ab/ab428_amounts_transferred_line_42",
            ]
        },
        "produces": {"output": IDENTIFIER},
    }


def test_line_43_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = alberta_kinds().kind(IDENTIFIER)

    assert kind is AB428_CREDITS_SUBTOTAL_LINE_43
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
