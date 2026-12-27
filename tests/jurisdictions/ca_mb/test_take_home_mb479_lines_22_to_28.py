"""MB479 (2025) lines 22 to 28, the homeowners affordability tax credit, from the real parts.

Form text (Form MB479, CRA 5007-TC, page 2, confirmed): "Line 22 and line 61160: Line 20 plus line
21 ="; "Line 23: Base amount 1,500"; "Line 24: Number of days at address (total of column B above)
Line 61163 divided by 365 ="; "Line 25: Line 23 multiplied by line 24 ="; "Line 26: Enter whichever
is less: amount from line 22 or line 25."; "Line 27: Amount from line 21"; "Line 28: Line 26 minus
line 27 (if negative, enter "0") Homeowners affordability tax credit =".

Line 22 core/sum (blank 20 and 21 read 0); line 23 core/credit_amount (the 1,500 dataset); line
24 is three steps: the 365 dataset (core/credit_amount), the days checked against it
(core/at_most, a refusal above 365), and core/divide, rounded to the cent; line 25
core/multiply, line 23 times line 24 to the cent; line 26 core/lesser_of; line 28 is four steps:
the age-16 flag (core/first_record_count, Guide 5007-PC page 11: 16 or older at the end of the
year, a blank birth year claims), line 26 minus line 21 (core/subtract_not_below_zero, blank line
21 read 0), ca/count_by_conditions of the flag and line 7's not-resident answer, and
core/times_count by that count. Line 27 has no step: it copies line 21.

The input part and the six line parts are loaded under a test-local header and form declaration,
over the Manitoba package list of `support.py`. The figures are hand-computed from the printed
form, not a CRA example. Line 53's wiring is not tested here.
"""

from __future__ import annotations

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
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_mb.support import (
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
SCHOOL_TAXES = "ca-mb/mb479_school_taxes_line_20"
ADVANCE = "ca-mb/mb479_homeowners_advance_line_21"
DAYS = "ca-mb/mb479_days_at_address_line_24"
DAYS_CHECKED = "ca-mb/mb479_days_at_address_checked_line_24"
LINE_22 = "ca-mb/mb479_school_taxes_plus_advance_line_22"
LINE_23 = "ca-mb/mb479_homeowners_base_amount_line_23"
DAYS_IN_YEAR = "ca-mb/mb479_days_in_year"
LINE_24 = "ca-mb/mb479_days_divided_by_365_line_24"
LINE_25 = "ca-mb/mb479_homeowners_credit_by_days_line_25"
LINE_26 = "ca-mb/mb479_homeowners_credit_before_advance_line_26"
LINE_28 = "ca-mb/mb479_homeowners_affordability_credit_line_28"
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
INPUTS = "mb479_lines_20_21_24_inputs.yaml"
LINE_PARTS = (
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
)
# Line 28 reads line 7's checked "not a resident" answer, so line 7 and its answers are real too.
LINE_7_PARTS = ("mb479_line_7_inputs.yaml", "mb479_line_7.yaml")
CENT = "ca-mb/cent_rounding"
FEDERAL_FORM_NAMES = (
    "schedule_8",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)
AGE_16 = "ca-mb/mb479_age_16_or_older"
CONDITIONS_28 = "ca-mb/mb479_homeowners_credit_conditions_count_line_28"
BEFORE_AGE = "ca-mb/mb479_homeowners_credit_before_age_check"

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent(f"""\
    form:
      name: {FORM_NAME}
      required: true
      exports:
        - {LINE_22}
        - {LINE_23}
        - {LINE_24}
        - {LINE_25}
        - {LINE_26}
        - {LINE_28}
        - ca-mb/mb479_basic_credit_line_7
    capabilities: []
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, a form declaration and the
    real input and line parts, every other namespace being the package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    parts = [
        *form_parts(*FEDERAL_FORM_NAMES),
        *(MB_PARTS / name for name in (INPUTS, *LINE_PARTS, *LINE_7_PARTS)),
    ]
    for number, part in enumerate(parts, start=2):
        text = part.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{part.name}").write_text(text, encoding="utf-8")
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _sheet(tmp_path: Path, birth_year: int | None = None, **given: str) -> Worksheet:
    identifiers = {"school": SCHOOL_TAXES, "advance": ADVANCE, "days": DAYS}
    kinds = manitoba_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    artifacts += [Artifact(kinds.kind(identifiers[key]), D(value)) for key, value in given.items()]
    (sheet,) = _service(tmp_path).compute(TaxCalculationRequest(CODE, 2025, tuple(artifacts)))[
        FORM_NAME
    ]
    return sheet


def _figures(sheet: Worksheet) -> tuple[str, ...]:
    kinds = manitoba_kinds()
    return tuple(
        str(sheet.get(kinds.kind(identifier)).value)
        for identifier in (LINE_22, LINE_25, LINE_26, LINE_28)
    )


@pytest.mark.parametrize(
    ("school", "advance", "days", "expected"),
    [
        # line 22, line 25, line 26, line 28
        ("2000", "0", "365", ("2000.00", "1500.00", "1500.00", "1500.00")),
        ("1200", "800", "365", ("2000.00", "1500.00", "1500.00", "700.00")),
        # Line 24 is 182 / 365 = 0.50 to the cent; 1,500 x 0.50 = 750.00.
        ("2000", "0", "182", ("2000.00", "750.00", "750.00", "750.00")),
        ("400", "0", "365", ("400.00", "1500.00", "400.00", "400.00")),
        # The advance (1,600) is above line 26 (1,500), so line 28 stops at 0.
        ("0", "1600", "365", ("1600.00", "1500.00", "1500.00", "0.00")),
    ],
)
def test_lines_22_25_26_and_28_at_the_forms_figures(
    tmp_path: Path, school: str, advance: str, days: str, expected: tuple[str, ...]
) -> None:
    sheet = _sheet(tmp_path, school=school, advance=advance, days=days)

    assert _figures(sheet) == expected
    assert str(sheet.get(manitoba_kinds().kind(LINE_23)).value) == "1500.00"


def test_nothing_given_makes_every_line_0_00(tmp_path: Path) -> None:
    # Lines 20 and 21 are blank, read as 0; line 24 defaults to 0 days, so line 25 is 0.00 too.
    assert _figures(_sheet(tmp_path)) == ("0.00", "0.00", "0.00", "0.00")


def _step(name: str, reference: str | None, **rest: Any) -> dict[str, Any]:
    head = {"name": name} | ({"reference": reference} if reference else {})
    return head | rest


EXPECTED_PARTS = {
    "mb479_line_22.yaml": [
        _step(
            "core/sum",
            "22",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"parts": [SCHOOL_TAXES, ADVANCE]},
            blank={SCHOOL_TAXES: "0", ADVANCE: "0"},
            produces={"output": LINE_22},
        )
    ],
    "mb479_line_23.yaml": [
        {
            "name": "core/credit_amount",
            "title": "Base amount",
            "reference": "23",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/homeowners_credit_base_amount"},
            "produces": {"output": LINE_23},
        }
    ],
    "mb479_line_24.yaml": [
        {
            "name": "core/credit_amount",
            "title": "Days in the year",
            "unit": "core/days",
            "params": {"amount": "ca-mb/homeowners_credit_days_in_year"},
            "produces": {"output": DAYS_IN_YEAR},
        },
        {
            "name": "core/at_most",
            "title": "Days at address, at most the days in the year",
            "unit": "core/days",
            "consumes": {"amount": DAYS, "bound": DAYS_IN_YEAR},
            "produces": {"output": DAYS_CHECKED},
        },
        {
            "name": "core/divide",
            "reference": "24",
            "params": {"rounding": "ca-mb/homeowners_credit_days_ratio_rounding"},
            "consumes": {"dividend": DAYS_CHECKED, "divisor": DAYS_IN_YEAR},
            "produces": {"output": LINE_24},
        },
    ],
    "mb479_line_25.yaml": [
        _step(
            "core/multiply",
            "25",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"multiplicand": LINE_23, "multiplier": LINE_24},
            produces={"output": LINE_25},
        )
    ],
    "mb479_line_26.yaml": [
        _step(
            "core/lesser_of",
            "26",
            unit="ca/cad",
            consumes={"amounts": [LINE_22, LINE_25]},
            produces={"output": LINE_26},
        )
    ],
    "mb479_line_28.yaml": [
        {
            "name": "core/first_record_count",
            "title": "Aged 16 or older at the end of the year",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.age_16_or_older"},
            "blank": {"records": {"ca/age_16_or_older": "pass_on"}},
            "produces": {"output": AGE_16},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Homeowners affordability tax credit before the age check",
            "unit": "ca/cad",
            "params": {"rounding": CENT},
            "consumes": {"amount": LINE_26, "less": ADVANCE},
            "blank": {"less": "0"},
            "produces": {"output": BEFORE_AGE},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Can claim the homeowners affordability tax credit",
            "params": {"conditions": "ca-mb/homeowners_and_renters_credits_conditions"},
            "consumes": {
                "counts": [AGE_16, "ca-mb/mb479_not_resident_line_7_checked"],
                "amounts": [],
            },
            "blank": {"counts": "1"},
            "produces": {"output": CONDITIONS_28},
        },
        {
            "name": "core/times_count",
            "title": "Homeowners affordability tax credit",
            "reference": "28",
            "unit": "ca/cad",
            "params": {"rounding": CENT},
            "consumes": {"amount": BEFORE_AGE, "count": CONDITIONS_28},
            "produces": {"output": LINE_28},
        },
    ],
}


@pytest.mark.parametrize("name", LINE_PARTS)
def test_each_part_is_as_the_form_prints_it(name: str) -> None:
    part = yaml.safe_load((MB_PARTS / name).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == EXPECTED_PARTS[name]


def test_each_new_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    for identifier in (
        LINE_22,
        LINE_23,
        DAYS_IN_YEAR,
        DAYS_CHECKED,
        LINE_24,
        LINE_25,
        LINE_26,
        BEFORE_AGE,
        LINE_28,
    ):
        kind = manitoba_kinds().kind(identifier)

        assert isinstance(kind, AmountKind), identifier
        assert kind.identifier == identifier
        assert kind.value_type is Decimal
        assert non_negative(kind), identifier


def test_a_day_above_the_days_of_the_year_is_refused_not_capped(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(tmp_path, school="2000", advance="0", days="366")


def test_line_24_is_the_days_divided_by_365_to_the_cent(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, school="2000", advance="0", days="182")

    assert str(sheet.get(manitoba_kinds().kind(LINE_24)).value) == "0.50"


def test_a_filer_under_16_at_the_end_of_the_year_has_no_homeowners_credit(tmp_path: Path) -> None:
    kind = manitoba_kinds().kind(LINE_28)
    # Born in 2010 is 15 at the end of 2025; born in 2009 is 16.
    under = _sheet(tmp_path / "under", birth_year=2010, school="2000", advance="0", days="365")
    older = _sheet(tmp_path / "older", birth_year=2009, school="2000", advance="0", days="365")
    blank = _sheet(tmp_path / "blank", school="2000", advance="0", days="365")

    assert str(under.get(kind).value) == "0.00"
    assert str(older.get(kind).value) == "1500.00"
    assert str(blank.get(kind).value) == "1500.00"
