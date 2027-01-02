"""MB479 (2025) line 53, line 41 plus line 52, from the real parts.

Form text (Form MB479, CRA 5007-TC, confirmed): "If you are not claiming the homeowners
affordability tax credit, renters affordability tax credit, or seniors school tax rebate, enter "0"
on line 53 and continue at line 54."; "Line 53: Line 41 plus line 52 =". Line 41 copies line 40, so
it gets no step. Line 53 prints no label, so its step has no title. It is one core/sum over line 40
(the homeowners and renters credits) and line 52 (the seniors school tax rebate); both are always
figures, so nothing is blank. The caller gives the form's own inputs (school taxes, the advance and
days at address of lines 20, 21 and 24, rent paid and months of lines 30 and 37, the year of birth),
never line 53 itself.

The real parts of lines 1 to 53 are loaded under a test-local header and form declaration. The
figures are hand-computed from the printed form, not a CRA example.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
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
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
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
CODE = JurisdictionCode("CA-MB")
FORM_NAME = "ca-mb/mb479"
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb479_line_53.yaml"
LINE_40 = "ca-mb/mb479_homeowners_and_renters_credits_line_40"
LINE_52 = "ca-mb/mb479_seniors_school_tax_rebate_line_52"
LINE_53 = "ca-mb/mb479_homeowner_renter_senior_credits_line_53"
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
DAYS = "ca-mb/mb479_days_at_address_line_24"
RENT_PAID = "ca-mb/mb479_rent_paid_line_30"
MONTHS_RENTED = "ca-mb/mb479_months_rented_line_37"
IDENTIFIERS = {"school": SCHOOL_TAXES, "days": DAYS, "rent": RENT_PAID, "months": MONTHS_RENTED}
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)
REAL_PARTS = (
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
        - ca-mb/mb479_homeowners_and_renters_credits_line_40
        - ca-mb/mb479_seniors_school_tax_rebate_line_52
        - ca-mb/mb479_homeowner_renter_senior_credits_line_53
        - ca-mb/mb479_personal_tax_credit_line_19
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5", "schedule_6")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    for name in REAL_PARTS:
        yield MB_PARTS / name
    yield MB428_LINE_16_STUB


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, a form declaration and the
    real parts, every other namespace being the package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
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
    tmp_path: Path, birth_year: int | None = None, salary: str = "30000", **given: str
) -> Worksheet:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    artifacts += [
        Artifact(manitoba_kinds().kind(IDENTIFIERS[key]), D(value)) for key, value in given.items()
    ]
    (sheet,) = _service(tmp_path).compute(TaxCalculationRequest(CODE, 2025, tuple(artifacts)))[
        FORM_NAME
    ]
    return sheet


def _value(sheet: Worksheet, identifier: str) -> Decimal:
    kind = manitoba_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return D(sheet.get(kind).value)


@pytest.mark.parametrize(
    ("birth_year", "given", "line_40", "line_52", "line_53"),
    [
        # Nothing given: no credit is claimed.
        (None, {}, "0.00", "0.00", "0.00"),
        # Renter only: rent 9,000.00 over 12 months.
        (1980, {"rent": "9000.00", "months": "12"}, "574.92", "0.00", "574.92"),
        # Homeowner only: school taxes 2,000.00 over 365 days.
        (1980, {"school": "2000.00", "days": "365"}, "1500.00", "0.00", "1500.00"),
        # Born 1950, line 6 under 63,500, homeowner: 1,500.00 plus the rebate of 235.00.
        (1950, {"school": "3000.00", "days": "365"}, "1500.00", "235.00", "1735.00"),
    ],
)
def test_line_53_is_line_40_plus_line_52(
    tmp_path: Path,
    birth_year: int | None,
    given: dict[str, str],
    line_40: str,
    line_52: str,
    line_53: str,
) -> None:
    sheet = _sheet(tmp_path, birth_year, **given)

    assert str(_value(sheet, LINE_40)) == line_40
    assert str(_value(sheet, LINE_52)) == line_52
    assert str(_value(sheet, LINE_53)) == line_53


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_has_one_untitled_sum_step_over_lines_40_and_52() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "53",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {"parts": [LINE_40, LINE_52]},
        "produces": {"output": LINE_53},
    }


def test_line_53_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = manitoba_kinds().kind(LINE_53)

    assert isinstance(kind, AmountKind)
    assert kind.identifier == LINE_53
    assert kind.value_type is Decimal
    assert non_negative(kind)
