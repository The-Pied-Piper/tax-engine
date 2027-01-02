"""MB479 (2025) line 60, line 58 plus line 59, from the salary alone, real parts.

Form text (Form MB479, CRA 5007-TC): "Line 58: Amount from line 57 of the previous page" and
"Line 60: Line 58 plus line 59 = ^". Line 58 is a copy of line 57, so it has no step. Line 60 prints
no label, so its step has no title. It is one core/sum over line 57 and the line 59 input, read as 0
when left blank, so the step prints its own "left blank, taken as 0" row.

The test composes the T1 employment income form, the real Schedule 8 parts, the real T1 taxable
income parts, the real MB479 parts of lines 1 to 7, 17, 18, 19, 53, 55, 56 and 57, the line 59
input part and the new `mb479_line_60.yaml`, and types in only the salary (and, in some tests,
line 56 and line 59). The MB479 form declaration is made up here, exporting only lines 57 and 60.
The figures are line 57 with line 56 blank, which equals line 55 as its own test pins it
(95.65 / 0.00 / 0.00 / 0.00). They are hand-computed from the printed forms, not a CRA example.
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
LINE_PART = MB_PARTS / "mb479_line_60.yaml"
FORM_NAME = "ca-mb/mb479"
IDENTIFIER = "ca-mb/mb479_credits_line_60"
LINE_57 = "ca-mb/mb479_credits_line_57"
LINE_59 = "ca-mb/mb479_primary_caregiver_credit_line_59"
LINE_56 = "ca-mb/mb479_eia_mspd_number_line_56"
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
        - ca-mb/mb479_credits_line_57
        - ca-mb/mb479_credits_line_60
    capabilities: []
    """)

# salary, line 60: line 57 with line 56 blank, which is line 55; line 59 blank, read as 0.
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
    tmp_path: Path, salary: str, line_56: str | None = None, line_59: str | None = None
) -> Worksheet:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if line_56 is not None:
        given.append(Artifact(mb_catalog.MB479_EIA_MSPD_NUMBER_LINE_56, D(line_56)))
    if line_59 is not None:
        given.append(Artifact(manitoba_kinds().kind(LINE_59), D(line_59)))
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
def test_line_60_is_line_57_when_line_59_is_blank(
    tmp_path: Path, salary: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, salary)
    value = _line(sheet, IDENTIFIER)

    assert value == _line(sheet, LINE_57) == D(expected)
    assert str(value) == expected


@pytest.mark.parametrize(
    ("salary", "line_59", "expected"),
    [("70000", "1000.00", "1000.00"), ("10000", "100.00", "195.65")],
)
def test_line_60_adds_a_given_line_59_to_line_57(
    tmp_path: Path, salary: str, line_59: str, expected: str
) -> None:
    value = _line(_sheet(tmp_path, salary, line_59=line_59), IDENTIFIER)

    assert value == D(expected)
    assert str(value) == expected


def test_line_60_adds_line_59_to_an_entered_line_56_product(tmp_path: Path) -> None:
    # Line 57 at a 10,000 salary with line 56 of 2 is 191.30; plus line 59 of 10.10.
    value = _line(_sheet(tmp_path, "10000", line_56="2", line_59="10.10"), IDENTIFIER)

    assert value == D("201.40")


def test_the_sheet_prints_no_title_and_the_reference_of_line_60(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "10000")
    label = manitoba_kinds().kind(IDENTIFIER).label

    assert sheet.title(label) is None
    assert sheet.reference(label) == "60"


def test_the_part_is_one_untitled_sum_step_over_lines_57_and_59() -> None:
    (step,) = _steps()

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "60",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {"parts": [LINE_57, LINE_59]},
        "blank": {LINE_59: "0"},
        "produces": {"output": IDENTIFIER},
    }
    assert "title" not in step


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kind = manitoba_kinds().kind(IDENTIFIER)

    assert kind is mb_catalog.MB479_CREDITS_LINE_60
    assert isinstance(kind, AmountKind)
    assert kind.identifier == IDENTIFIER
    assert kind.value_type is Decimal
    assert non_negative(kind)
    with pytest.raises(NegativeArtifactError):
        Artifact(kind, D("-0.01"))
