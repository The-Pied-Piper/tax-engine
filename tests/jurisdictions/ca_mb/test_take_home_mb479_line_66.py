"""MB479 (2025) line 66, line 64 plus line 65, from the salary alone, real parts.

Form text (Form MB479, CRA 5007-TC): "Line 66 and line 61380: Line 64 plus line 65 = ^" and,
for line 65, "Enter your unused odour-control tax credit from your 2024 notice of assessment or
reassessment". Line 66 prints no label and no maximum, so its step has no title. It is one core/sum
over line 64 and the line 65 input, which is optional and read as 0 when left blank, so the step
carries a blank block and prints its own "left blank, taken as 0" row.

The test composes the T1 employment income form, the real Schedule 8 parts, the real T1 taxable
income parts, the real MB479 parts of lines 1 to 7, 17, 18, 19, 53, 55, 56, 57, 59, 60, 61, 62, 63
and 64, the line 65 input part and the new `mb479_line_66.yaml`, and types in only the salary (and,
in some tests, line 61 expenses and line 65). The MB479 form declaration is made up here, exporting
only lines 64, 65 and 66. The figures are line 64 with line 65 blank (95.65 / 0.00 / 0.00 / 0.00).
They are hand-computed from the printed forms, not a CRA example.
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
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import NegativeArtifactError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_mb.support import (
    MB428_LINE_16_STUB,
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb479_line_66.yaml"
FORM_NAME = "ca-mb/mb479"
IDENTIFIER = "ca-mb/mb479_credits_line_66"
LINE_64 = "ca-mb/mb479_credits_line_64"
LINE_65 = "ca-mb/mb479_odour_control_credit_line_65"
EXPENSES_61 = "ca-mb/mb479_fertility_treatment_expenses_line_61"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)
MB479_PARTS = (
    "mb479_line_1.yaml",
    "mb479_line_2.yaml",
    "mb479_line_3.yaml",
    "mb479_line_4.yaml",
    "mb479_line_5.yaml",
    "mb479_line_1_column_2.yaml",
    "mb479_line_2_column_2.yaml",
    "mb479_line_3_column_2.yaml",
    "mb479_line_4_column_2.yaml",
    "mb479_line_5_column_2.yaml",
    "mb479_column_2_inputs.yaml",
    "mb479_column_2_completed.yaml",
    "mb479_line_6.yaml",
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
    "mb479_line_13_dependants_inputs.yaml",
    "mb479_line_14_dependants_inputs.yaml",
    "mb479_line_15_dependants_inputs.yaml",
    "mb479_line_16_dependants_inputs.yaml",
    "mb479_line_13.yaml",
    "mb479_line_8.yaml",
    "mb479_line_9_inputs.yaml",
    "mb479_line_9.yaml",
    "mb479_line_12_inputs.yaml",
    "mb479_line_10.yaml",
    "mb479_line_11.yaml",
    "mb479_line_12.yaml",
    "mb479_line_14_inputs.yaml",
    "mb479_line_14_amount.yaml",
    "mb479_line_14.yaml",
    "mb479_line_15_inputs.yaml",
    "mb479_line_15_amount.yaml",
    "mb479_line_15.yaml",
    "mb479_line_16_inputs.yaml",
    "mb479_line_16_amount.yaml",
    "mb479_line_16.yaml",
    "mb479_lines_15_and_16_higher_net_income.yaml",
    "mb479_line_17.yaml",
    "mb479_line_18.yaml",
    "mb479_line_19.yaml",
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    "mb479_lines_30_37_inputs.yaml",
    "mb479_line_31.yaml",
    "mb479_line_32.yaml",
    "mb479_line_33.yaml",
    "mb479_line_34.yaml",
    "mb479_line_35.yaml",
    "mb479_line_36.yaml",
    "mb479_line_38.yaml",
    "mb479_line_39.yaml",
    "mb479_line_40.yaml",
    "mb479_line_44.yaml",
    "mb479_line_46.yaml",
    "mb479_line_47.yaml",
    "mb479_line_49.yaml",
    "mb479_line_50.yaml",
    "mb479_line_52.yaml",
    "mb479_line_53.yaml",
    "mb479_line_55.yaml",
    "mb479_line_56_input.yaml",
    "mb479_line_57.yaml",
    "mb479_line_59_input.yaml",
    "mb479_line_60.yaml",
    "mb479_line_61_input.yaml",
    "mb479_line_61.yaml",
    "mb479_line_62.yaml",
    "mb479_line_63_input.yaml",
    "mb479_line_64.yaml",
    "mb479_line_65_input.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-mb/mb479
      required: true
      exports:
        - ca-mb/mb479_credits_line_64
        - ca-mb/mb479_odour_control_credit_line_65
        - ca-mb/mb479_credits_line_66
    capabilities: []
    """)

# salary, line 66: line 64 plus line 65, with line 65 left blank and read as 0.
CASES = [
    ("10000", "95.65"),
    ("200000", "0.00"),
]


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5", "schedule_6")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    for name in MB479_PARTS:
        yield MB_PARTS / name
    yield MB428_LINE_16_STUB
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, form declaration and the
    real part files, every other namespace being the Manitoba package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=2):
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


def _sheet(
    tmp_path: Path,
    salary: str,
    expenses_61: str | None = None,
    line_65: str | None = None,
) -> Worksheet:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if expenses_61 is not None:
        given.append(Artifact(manitoba_kinds().kind(EXPENSES_61), D(expenses_61)))
    if line_65 is not None:
        given.append(Artifact(manitoba_kinds().kind(LINE_65), D(line_65)))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def _line(sheet: Worksheet, identifier: str) -> Decimal:
    return D(sheet.get(manitoba_kinds().kind(identifier)).value)


def _steps() -> list[dict[str, Any]]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    steps = part["capabilities"]
    assert isinstance(steps, list)
    assert all(isinstance(step, dict) for step in steps)
    return steps


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_66_is_line_64_when_line_65_is_blank(
    tmp_path: Path, salary: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, salary)
    value = _line(sheet, IDENTIFIER)

    assert value == _line(sheet, LINE_64) == D(expected)
    assert str(value) == expected


@pytest.mark.parametrize(
    ("salary", "line_65", "expected"),
    [("70000", "400", "400.00"), ("10000", "100", "195.65")],
)
def test_line_66_adds_a_given_line_65_to_line_64(
    tmp_path: Path, salary: str, line_65: str, expected: str
) -> None:
    value = _line(_sheet(tmp_path, salary, line_65=line_65), IDENTIFIER)

    assert value == D(expected)
    assert str(value) == expected


def test_line_66_adds_line_65_to_an_entered_line_61_through_line_64(tmp_path: Path) -> None:
    # Line 64 at 70,000 with 50,000 of expenses is line 61 capped at 16,000.00; plus line 65 of 250.
    sheet = _sheet(tmp_path, "70000", expenses_61="50000", line_65="250")

    assert _line(sheet, LINE_64) == D("16000.00")
    value = _line(sheet, IDENTIFIER)
    assert value == D("16250.00")
    assert str(value) == "16250.00"


def test_the_sheet_prints_no_title_and_the_reference_of_line_66(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "10000")
    label = manitoba_kinds().kind(IDENTIFIER).label

    assert sheet.title(label) is None
    assert sheet.reference(label) == "66"


def test_the_part_is_one_untitled_sum_step_over_lines_64_and_65() -> None:
    (step,) = _steps()

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "66",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {"parts": [LINE_64, LINE_65]},
        "blank": {LINE_65: "0"},
        "produces": {"output": IDENTIFIER},
    }
    assert "title" not in step


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = manitoba_kinds().kind(IDENTIFIER)

    assert kind is mb_catalog.MB479_CREDITS_LINE_66
    assert isinstance(kind, AmountKind)
    assert kind.identifier == IDENTIFIER
    assert kind.value_type is Decimal
    assert non_negative(kind)
    with pytest.raises(NegativeArtifactError):
        Artifact(kind, D("-0.01"))


def test_a_negative_line_65_is_refused_by_its_kind() -> None:
    kind = manitoba_kinds().kind(LINE_65)

    assert non_negative(kind)
    with pytest.raises(NegativeArtifactError):
        Artifact(kind, D("-0.01"))
