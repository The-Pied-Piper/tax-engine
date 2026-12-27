"""BC428 (2025) line 58, line 56 plus line 57, from the salary alone, real parts.

Form text (Form BC428, CRA 5010-C, read 2026-11-14): "Line 58: Line 56 plus line 57 = ^". Line 57
(donations and gifts) is worksheet line 10 of Worksheet BC428, built from Schedule 9 line 12 and
0.00 for a salary-only caller, so line 58 is one core/sum over line 56 and line 57, no blank rule.

The test composes the T1 employment income form, the real Schedule 8, Schedule 9 and T2204 parts,
the real line 1, 16, 25, 27, 29, 33, 35, 37, 40, 45, 54 and 56 parts, the line 36 and line 53 input
parts, the Worksheet BC428 donations parts and the new `bc428_line_58.yaml`, and types in only the
salary (and, in one test, Schedule 9 line 12). The form declaration is made up here, exporting only
line 58. The figures are hand-computed from the printed forms (not a CRA example): with no
donations, line 58 is line 56.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent

import pytest
import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_bc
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
from tax_engine.jurisdictions.ca_bc.catalog import (
    BC428_SUBTOTAL_LINE_58,
)
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_bc.support import (
    BC428_S2_FORM,
    british_columbia_capabilities,
    british_columbia_kinds,
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)
from tests.kinds import non_negative

D = Decimal
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)
BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
LINE_PART = BC_PARTS / "bc428_line_58.yaml"
IDENTIFIER = "ca-bc/bc428_subtotal_line_58"

HEADER = dedent("""\
    jurisdiction: CA-BC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-bc/bc428
      required: true
      exports:
        - ca-bc/bc428_subtotal_line_58
    capabilities: []
    """)

# salary, line 58 (line 56, which is line 54 times 0.0506, plus a blank line 57). At $200,000 lines
# 27 and 29 are at their maximums.
CASES = [
    ("17000", "702.28"),
    ("200000", "878.70"),
]


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_5")
    yield from form_parts("schedule_8")
    yield from form_parts("t2204")
    yield from form_parts("schedule_9")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    yield BC_PARTS / "bc428_line_16.yaml"
    yield BC_PARTS / "bc428_line_17_worksheet_lines_1_to_3.yaml"
    yield BC_PARTS / "bc428_line_17_worksheet_lines_4_to_7.yaml"
    yield BC_PARTS / "bc428_line_17.yaml"
    yield BC_PARTS / "bc428_line_18.yaml"
    yield BC_PARTS / "bc428_line_19.yaml"
    yield BC_PARTS / "bc428_line_20.yaml"
    yield BC_PARTS / "bc428_line_21.yaml"
    yield BC_PARTS / "bc428_line_22.yaml"
    yield BC_PARTS / "bc428_line_23.yaml"
    yield BC_PARTS / "bc428_line_25.yaml"
    yield BC_PARTS / "bc428_line_27.yaml"
    yield BC_PARTS / "bc428_line_29.yaml"
    yield BC_PARTS / "bc428_line_33.yaml"
    yield BC_PARTS / "bc428_line_35.yaml"
    yield BC_PARTS / "bc428_line_36_input.yaml"
    yield BC_PARTS / "bc428_line_36.yaml"
    yield BC_PARTS / "bc428_line_37.yaml"
    yield BC_PARTS / "bc428_line_40.yaml"
    yield BC_PARTS / "bc428_line_41.yaml"
    yield BC_PARTS / "bc428_line_44.yaml"
    yield BC_PARTS / "bc428_line_45.yaml"
    yield BC_PARTS / "bc428_line_46.yaml"
    yield BC_PARTS / "bc428_line_47.yaml"
    yield BC_PARTS / "bc428_line_49.yaml"
    yield BC_PARTS / "bc428_line_50.yaml"
    yield BC_PARTS / "bc428_line_51.yaml"
    yield BC_PARTS / "bc428_line_52_input.yaml"
    yield BC_PARTS / "bc428_line_53.yaml"
    yield BC_PARTS / "bc428_line_54.yaml"
    yield BC_PARTS / "bc428_line_56.yaml"
    yield BC_PARTS / "bc428_line_1.yaml"
    yield BC_PARTS / "bc428_line_57_worksheet_lines_1_to_6.yaml"
    yield BC_PARTS / "bc428_line_57_worksheet_lines_7_to_10.yaml"
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary British Columbia manifest of a test header, a form declaration
    and the real part files, every other namespace being the British Columbia package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_s2_form.yaml").write_text(BC428_S2_FORM, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, found in enumerate(dict.fromkeys(_part_files()), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**british_columbia_packages().roots(), Namespace("ca-bc"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, british_columbia_kinds(), british_columbia_units()),
        YamlParameterSource(
            british_columbia_packages().roots(),
            british_columbia_parameter_parsers(),
            british_columbia_units(),
        ),
        british_columbia_capabilities(),
    )


def _sheet(tmp_path: Path, salary: str, *extra: Artifact[Decimal]) -> Worksheet:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary)), *extra]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-bc/bc428"]
    return sheet


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_58_is_line_56_when_line_57_is_blank(
    tmp_path: Path, salary: str, expected: str
) -> None:
    assert _sheet(tmp_path, salary).get(BC428_SUBTOTAL_LINE_58).value == D(expected)


def test_line_58_adds_line_57_when_schedule_9_has_donations(tmp_path: Path) -> None:
    # Schedule 9 line 12 of 1,000 gives line 57 of 144.52 (worksheet line 10), so 875.44 + 144.52.
    line_12 = Artifact(british_columbia_kinds().kind("ca/donations_and_gifts_line_12"), D("1000"))
    sheet = _sheet(tmp_path, "70000", line_12)

    assert sheet.get(BC428_SUBTOTAL_LINE_58).value == D("1019.96")


def _part() -> dict[str, object]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_has_one_sum_step_over_line_56_and_line_57() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-bc/bc428"}
    capabilities = part["capabilities"]
    assert isinstance(capabilities, list)
    (step,) = capabilities
    assert isinstance(step, dict)
    assert list(step) == [
        "name",
        "reference",
        "unit",
        "params",
        "consumes",
        "produces",
    ]
    assert step == {
        "name": "core/sum",
        "reference": "58",
        "unit": "ca/cad",
        "params": {"rounding": "ca-bc/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-bc/bc428_at_rate_line_56",
                "ca-bc/worksheet_bc428_donations_line_10",
            ]
        },
        "produces": {"output": IDENTIFIER},
    }


def test_line_58_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = british_columbia_kinds().kind(IDENTIFIER)

    assert kind is BC428_SUBTOTAL_LINE_58
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
