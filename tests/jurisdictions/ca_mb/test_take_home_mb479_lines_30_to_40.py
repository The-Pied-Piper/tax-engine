"""MB479 (2025) lines 30 to 40, the renters affordability tax credit, from the real parts.

Form text (Form MB479, CRA 5007-TC, page 3, confirmed): "Line 29: Amount from line 28 of the
previous page"; "Line 30 and line 61165: Rent paid (total of column B above)"; "If you (or your
spouse or common-law partner) were 65 years of age or older at the end of the year, complete lines
31 to 35. If both of you were under 65 years of age at the end of the year, enter "0" on line 35 and
continue at line 36."; "Line 31: Base amount 903.57"; "Line 32: Amount from line 6 multiplied by
0.8214% (maximum $328.57) ="; "Line 33: Line 31 minus line 32 ="; "Line 34: Number of months in the
year 12"; "Line 35: Line 33 divided by line 34 ="; "Line 36: Enter whichever is more: amount from
line 35 or $47.91."; "Line 37 and line 61167: Number of months (total of column C above)"; "Line 38:
Line 36 multiplied by line 37 ="; "Line 39: Enter whichever is less: amount from line 30 or line 38.
Renters tax credit"; "Line 40: Line 29 plus line 39 =".

Lines 30 and 37 are inputs (0 when not given). Line 31, 34 and the 47.91 are core/credit_amount
datasets; line 32 is core/apply_rate, the printed maximum and core/lesser_of; line 33 core/subtract;
line 35 is three steps (the 65 flag, core/divide to the cent, core/times_count by the flag);
line 36 core/greater_of; line 38 is two steps (core/at_most, a refusal of months above the 12 of
line 34, then core/multiply); line 39 is three steps (the 16 flag, core/lesser_of,
core/times_count by the flag: 0.00 for a filer under 16); line 40 core/sum of line 28
(line 29 copies it) and line 39. The figures are hand-computed from the printed form, not a CRA
example. The spouse or common-law partner's age is not modelled. Line 53 is not wired here.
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
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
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
RENT = "ca-mb/mb479_rent_paid_line_30"
MONTHS = "ca-mb/mb479_months_rented_line_37"
PARTNER_INCOME = "ca/spouse_net_income_line_4"
LINE_6 = "ca-mb/mb479_family_income_line_6"
LINE_28 = "ca-mb/mb479_homeowners_affordability_credit_line_28"
LINE_31 = "ca-mb/mb479_renters_base_amount_line_31"
RATE_PRODUCT = "ca-mb/mb479_renters_family_income_amount"
MAXIMUM = "ca-mb/mb479_renters_family_income_maximum"
LINE_32 = "ca-mb/mb479_renters_family_income_reduction_line_32"
LINE_33 = "ca-mb/mb479_renters_base_less_reduction_line_33"
LINE_34 = "ca-mb/mb479_renters_months_in_year_line_34"
AGE_65 = "ca-mb/mb479_renters_age_65_or_older"
AGE_16 = "ca-mb/mb479_renters_age_16_or_older"
CONDITIONS_39 = "ca-mb/mb479_renters_credit_conditions_count_line_39"
CREDIT_BEFORE_AGE = "ca-mb/mb479_renters_credit_before_age_check"
BEFORE_AGE = "ca-mb/mb479_renters_monthly_amount_before_age_check"
LINE_35 = "ca-mb/mb479_renters_monthly_amount_line_35"
MINIMUM = "ca-mb/mb479_renters_monthly_minimum"
LINE_36 = "ca-mb/mb479_renters_monthly_credit_line_36"
MONTHS_CHECKED = "ca-mb/mb479_months_rented_checked_line_37"
LINE_38 = "ca-mb/mb479_renters_credit_by_months_line_38"
LINE_39 = "ca-mb/mb479_renters_credit_line_39"
LINE_40 = "ca-mb/mb479_homeowners_and_renters_credits_line_40"
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
INPUTS = "mb479_lines_30_37_inputs.yaml"
LINE_PARTS = (
    "mb479_line_31.yaml",
    "mb479_line_32.yaml",
    "mb479_line_33.yaml",
    "mb479_line_34.yaml",
    "mb479_line_35.yaml",
    "mb479_line_36.yaml",
    "mb479_line_38.yaml",
    "mb479_line_39.yaml",
    "mb479_line_40.yaml",
)
# Real parts these lines read: line 32 reads line 6 (lines 1 to 5 of both columns feed it),
# line 40 reads line 28 (lines 20 to 26 and their inputs feed it). The inputs part of lines 30 and
# 37 is tested in `test_take_home_mb479_lines_30_37_inputs.py`.
READ_PARTS = (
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
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    # Lines 28 and 39 read line 7's checked "not a resident" answer, so line 7 is real too.
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
    "mb479_line_9_inputs.yaml",
    "mb479_line_9.yaml",
)
CENT = "ca-mb/cent_rounding"
FEDERAL_FORM_NAMES = (
    "schedule_8",
    "schedule_5",
    "schedule_6",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)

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
        - {LINE_6}
        - ca-mb/mb479_basic_credit_line_7
        - ca-mb/mb479_basic_credit_spouse_line_9
        - {LINE_28}
        - {LINE_32}
        - {LINE_35}
        - {LINE_36}
        - {LINE_38}
        - {LINE_39}
        - {LINE_40}
    capabilities: []
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, a form declaration and the
    real input and line parts, every other namespace being the package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    names = (*READ_PARTS, INPUTS, *LINE_PARTS)
    parts = [*form_parts(*FEDERAL_FORM_NAMES), *(MB_PARTS / name for name in names)]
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


def _sheet(
    tmp_path: Path, birth_year: int | None = None, salary: str = "0", **given: str
) -> Worksheet:
    identifiers = {"rent": RENT, "months": MONTHS, "partner": PARTNER_INCOME}
    kinds = manitoba_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    if "partner" in given:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1))
    artifacts += [Artifact(kinds.kind(identifiers[key]), D(value)) for key, value in given.items()]
    (sheet,) = _service(tmp_path).compute(TaxCalculationRequest(CODE, 2025, tuple(artifacts)))[
        FORM_NAME
    ]
    return sheet


def _figure(sheet: Worksheet, identifier: str) -> str:
    return str(sheet.get(manitoba_kinds().kind(identifier)).value)


def _value(sheet: Worksheet, identifier: str) -> Decimal:
    """The figure as a number, so a zero compares equal whatever its scale."""
    value = sheet.get(manitoba_kinds().kind(identifier)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("rent", "months", "expected"),
    [
        # Under 65, so line 35 is 0 and line 36 is the 47.91: line 38, line 39, line 40.
        ("9000", "12", ("47.91", "574.92", "574.92", "574.92")),
        ("300", "12", ("47.91", "574.92", "300.00", "300.00")),
        ("9000", "6", ("47.91", "287.46", "287.46", "287.46")),
        ("9000", "0", ("47.91", "0.00", "0.00", "0.00")),
    ],
)
def test_lines_36_38_39_and_40_for_a_filer_under_65(
    tmp_path: Path, rent: str, months: str, expected: tuple[str, ...]
) -> None:
    sheet = _sheet(tmp_path, rent=rent, months=months)

    line_36, line_38, line_39, line_40 = expected
    assert _value(sheet, LINE_36) == D(line_36)
    assert _figure(sheet, LINE_38) == line_38
    # Line 39 is the lesser of two amounts and keeps the scale of the one it picks (the rent as
    # typed), so it is compared as a number; line 40 sums to the cent.
    assert _value(sheet, LINE_39) == D(line_39)
    assert _figure(sheet, LINE_40) == line_40
    assert _value(sheet, LINE_35) == D("0.00")


def test_a_month_above_the_months_of_the_year_is_refused_not_capped(tmp_path: Path) -> None:
    with pytest.raises(InputAboveBoundError):
        _sheet(tmp_path, rent="99999", months="13")


def test_nothing_given_makes_the_renters_credit_0_00(tmp_path: Path) -> None:
    # Lines 30 and 37 are 0 when not given; line 40 is then line 28 alone (no homeowners input: 0).
    sheet = _sheet(tmp_path)

    assert _value(sheet, LINE_39) == 0
    assert _figure(sheet, LINE_40) == "0.00"


def test_line_40_adds_line_28_and_line_39(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, rent="300", months="12")

    assert _figure(sheet, LINE_28) == "0.00"
    assert _figure(sheet, LINE_40) == "300.00"


def test_born_1950_with_no_family_income_uses_lines_31_to_35(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, birth_year=1950, rent="20000", months="12")

    assert _figure(sheet, LINE_6) == "0.00"
    assert _figure(sheet, LINE_31) == "903.57"
    assert _figure(sheet, LINE_32) == "0.00"
    assert _figure(sheet, LINE_33) == "903.57"
    assert _value(sheet, LINE_35) == D("75.30")
    assert _value(sheet, LINE_36) == D("75.30")
    # Line 35 is 903.57 / 12 = 75.2975, 75.30 to the cent; line 38 is 75.30 x 12.
    assert _figure(sheet, LINE_38) == "903.60"
    assert _value(sheet, LINE_39) == D("903.60")
    assert _figure(sheet, LINE_40) == "903.60"


def test_born_1950_with_family_income_100000_stops_line_32_at_its_maximum(tmp_path: Path) -> None:
    # 100,000 x 0.8214% = 821.40, above the printed maximum 328.57. Line 33 is 575.00; line 35 is
    # 575.00 / 12 = 47.9166..., 47.92 to the cent, more than 47.91, so line 36 is that; line 38 is
    # 47.92 x 12 = 575.04.
    sheet = _sheet(tmp_path, birth_year=1950, rent="20000", months="12", partner="100000")

    assert _figure(sheet, LINE_6) == "100000.00"
    assert _figure(sheet, RATE_PRODUCT) == "821.40"
    assert _figure(sheet, MAXIMUM) == "328.57"
    assert _figure(sheet, LINE_32) == "328.57"
    assert _figure(sheet, LINE_33) == "575.00"
    assert _value(sheet, BEFORE_AGE) == D("47.92")
    assert _value(sheet, LINE_35) == D("47.92")
    assert _value(sheet, LINE_36) == D("47.92")
    assert _figure(sheet, LINE_38) == "575.04"
    assert _value(sheet, LINE_39) == D("575.04")


def test_line_32_below_its_maximum_is_the_product(tmp_path: Path) -> None:
    # 20,000 x 0.8214% = 164.28: below the maximum, so line 32 is the product, line 33 is 739.29.
    sheet = _sheet(tmp_path, birth_year=1950, rent="20000", months="12", partner="20000")

    assert _figure(sheet, LINE_32) == "164.28"
    assert _figure(sheet, LINE_33) == "739.29"
    assert _value(sheet, LINE_35) == D("61.61")


def test_the_monthly_minimum_wins_when_line_35_is_below_it(tmp_path: Path) -> None:
    # Born in 1990 is under 65, so line 35 is 0 and the printed 47.91 is the greater of the two.
    sheet = _sheet(tmp_path, birth_year=1990, rent="9000", months="12")

    assert _value(sheet, LINE_35) == D("0.00")
    assert _value(sheet, LINE_36) == D("47.91")


def test_a_blank_birth_year_enters_0_on_line_35(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, rent="9000", months="12")

    assert _value(sheet, LINE_35) == D("0.00")


@pytest.mark.parametrize(("birth_year", "credit"), [(2009, "574.92"), (2010, "0.00")])
def test_a_filer_under_16_at_the_end_of_the_year_has_no_renters_credit(
    tmp_path: Path, birth_year: int, credit: str
) -> None:
    # Born in 2010 is 15 at the end of 2025; born in 2009 is 16. Rent of 9,000 for 12 months is
    # above line 38 (47.91 x 12 = 574.92), so line 38 is the lesser.
    sheet = _sheet(tmp_path, birth_year=birth_year, rent="9000", months="12")

    assert _figure(sheet, LINE_39) == credit
    assert _figure(sheet, LINE_40) == credit


def _step(name: str, reference: str | None, **rest: Any) -> dict[str, Any]:
    head = {"name": name} | ({"reference": reference} if reference else {})
    return head | rest


EXPECTED_PARTS = {
    "mb479_line_31.yaml": [
        {
            "name": "core/credit_amount",
            "title": "Base amount",
            "reference": "31",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/renters_credit_base_amount"},
            "produces": {"output": LINE_31},
        }
    ],
    "mb479_line_32.yaml": [
        {
            "name": "core/apply_rate",
            "title": "Family income multiplied by 0.8214%",
            "unit": "ca/cad",
            "params": {"rate": "ca-mb/renters_credit_income_rate"},
            "consumes": {"base": LINE_6},
            "produces": {"output": RATE_PRODUCT},
        },
        {
            "name": "core/credit_amount",
            "title": "Family income amount maximum",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/renters_credit_income_maximum"},
            "produces": {"output": MAXIMUM},
        },
        _step(
            "core/lesser_of",
            "32",
            unit="ca/cad",
            consumes={"amounts": [RATE_PRODUCT, MAXIMUM]},
            produces={"output": LINE_32},
        ),
    ],
    "mb479_line_33.yaml": [
        _step(
            "core/subtract",
            "33",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": LINE_31, "less": LINE_32},
            produces={"output": LINE_33},
        )
    ],
    "mb479_line_34.yaml": [
        {
            "name": "core/credit_amount",
            "title": "Number of months in the year",
            "reference": "34",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/renters_credit_months_in_year"},
            "produces": {"output": LINE_34},
        }
    ],
    "mb479_line_35.yaml": [
        {
            "name": "core/first_record_count",
            "title": "Aged 65 or older at the end of the year, for the renters credit",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.age_65_or_older"},
            "blank": {"records": {"ca/age_65_or_older": "pass_on"}},
            "produces": {"output": AGE_65},
        },
        {
            "name": "core/divide",
            "title": "Line 33 divided by line 34",
            "unit": "ca/cad",
            "params": {"rounding": CENT},
            "consumes": {"dividend": LINE_33, "divisor": LINE_34},
            "produces": {"output": BEFORE_AGE},
        },
        {
            "name": "core/times_count",
            "title": "Line 33 divided by line 34, entered as 0 when both are under 65",
            "reference": "35",
            "unit": "ca/cad",
            "params": {"rounding": CENT},
            "consumes": {"amount": BEFORE_AGE, "count": AGE_65},
            "blank": {"count": "0"},
            "produces": {"output": LINE_35},
        },
    ],
    "mb479_line_36.yaml": [
        {
            "name": "core/credit_amount",
            "title": "Monthly minimum",
            "unit": "ca/cad",
            "params": {"amount": "ca-mb/renters_credit_monthly_minimum"},
            "produces": {"output": MINIMUM},
        },
        _step(
            "core/greater_of",
            "36",
            unit="ca/cad",
            consumes={"amounts": [LINE_35, MINIMUM]},
            produces={"output": LINE_36},
        ),
    ],
    "mb479_line_38.yaml": [
        {
            "name": "core/at_most",
            "title": "Months rented, at most the months in the year",
            "unit": "core/months",
            "consumes": {"amount": MONTHS, "bound": LINE_34},
            "produces": {"output": MONTHS_CHECKED},
        },
        _step(
            "core/multiply",
            "38",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"multiplicand": LINE_36, "multiplier": MONTHS_CHECKED},
            produces={"output": LINE_38},
        ),
    ],
    "mb479_line_39.yaml": [
        {
            "name": "core/first_record_count",
            "title": "Aged 16 or older at the end of the year, for the renters credit",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.age_16_or_older"},
            "blank": {"records": {"ca/age_16_or_older": "pass_on"}},
            "produces": {"output": AGE_16},
        },
        {
            "name": "core/lesser_of",
            "title": "Renters tax credit before the age check",
            "unit": "ca/cad",
            "consumes": {"amounts": [RENT, LINE_38]},
            "produces": {"output": CREDIT_BEFORE_AGE},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Can claim the renters affordability tax credit",
            "params": {"conditions": "ca-mb/homeowners_and_renters_credits_conditions"},
            "consumes": {
                "counts": [AGE_16, "ca-mb/mb479_not_resident_line_7_checked"],
                "amounts": [],
            },
            "blank": {"counts": "1"},
            "produces": {"output": CONDITIONS_39},
        },
        {
            "name": "core/times_count",
            "title": "Renters tax credit",
            "reference": "39",
            "unit": "ca/cad",
            "params": {"rounding": CENT},
            "consumes": {"amount": CREDIT_BEFORE_AGE, "count": CONDITIONS_39},
            "produces": {"output": LINE_39},
        },
    ],
    "mb479_line_40.yaml": [
        _step(
            "core/sum",
            "40",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"parts": [LINE_28, LINE_39]},
            produces={"output": LINE_40},
        )
    ],
}


@pytest.mark.parametrize("name", LINE_PARTS)
def test_each_part_is_as_the_form_prints_it(name: str) -> None:
    part = yaml.safe_load((MB_PARTS / name).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == EXPECTED_PARTS[name]


def test_each_new_kind_is_a_registered_non_negative_kind() -> None:
    amounts = (
        RENT,
        MONTHS,
        MONTHS_CHECKED,
        LINE_31,
        RATE_PRODUCT,
        MAXIMUM,
        LINE_32,
        LINE_33,
        LINE_34,
        BEFORE_AGE,
        LINE_35,
        MINIMUM,
        LINE_36,
        LINE_38,
        CREDIT_BEFORE_AGE,
        LINE_39,
        LINE_40,
    )
    for identifier in amounts:
        kind = manitoba_kinds().kind(identifier)

        assert isinstance(kind, AmountKind), identifier
        assert kind.value_type is Decimal
        assert non_negative(kind), identifier
    for flag in (AGE_65, AGE_16):
        count = manitoba_kinds().kind(flag)
        assert isinstance(count, CountKind), flag
        assert non_negative(count), flag
