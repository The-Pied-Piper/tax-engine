"""MB479 (2025) lines 41 to 52, the seniors school tax rebate, from the real parts.

Form text (Form MB479, CRA 5007-TC, page 4, confirmed): "Complete lines 42 to 52 if all of the
following conditions are met: You (or your spouse or common-law partner) were a homeowner; You (or
your spouse or common-law partner) were65 years of age or older at the end of the year; Your family
income (line 6) is less than $63,500 Otherwise, enter "0" on line 52 and continue at line 53.";
"Line 44: Line 42 minus line 43 (if negative, enter "0") (maximum $235) ="; "Line 46: Base amount
40,000.00"; "Line 47: Line 45 minus line 46 (if negative, enter "0") ="; "Line 48: Applicable
percentage 1%"; "Line 49: Line 47 multiplied by the percentage from line 48 ="; "Line 50: Line 44
minus line 49 (if negative, enter "0") ="; "Line 52: Line 50 multiplied by line 51 Seniors school
tax rebate =".

Lines 41, 42, 43, 45 and 51 copy lines 40, 22, 26, 6 and 24: no step. Line 44 is two steps (line 22
less line 26 not below 0, then core/capped_amount at the printed maximum 235, a claim not a
refusal); line 46 core/credit_amount; line 47 and line 50 core/subtract_not_below_zero; line 49
core/apply_rate at the printed 1% (line 48 has no step); line 52 is six steps: the income limit
63,500, the limit less line 6 not below 0, a 0-or-1 gate on that, line 50 times line 24, that times
the gate, and core/times_count by the age 65 flag (blank read as 0).

The real parts of lines 1 to 8 and 20 to 26 are loaded under a test-local header and form
declaration. Line 6 is the salary less the enhanced CPP deduction (1% of the earnings above
$3,500, to the cent), so the salary cases are hand-computed from that; the limit cases give line 6
exactly through the partner's net income (column 2 of line 5), which line 6 adds to the
9,935.00 of a 10,000 salary. The figures are hand-computed from the printed form, not a CRA example.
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
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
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
DAYS = "ca-mb/mb479_days_at_address_line_24"
LINE_6 = "ca-mb/mb479_family_income_line_6"
LINE_22 = "ca-mb/mb479_school_taxes_plus_advance_line_22"
LINE_24 = "ca-mb/mb479_days_divided_by_365_line_24"
LINE_26 = "ca-mb/mb479_homeowners_credit_before_advance_line_26"
CONDITIONS_52 = "ca-mb/mb479_seniors_school_tax_rebate_conditions_count_line_52"
AGE_65 = "ca-mb/mb479_age_65_or_older"
BEFORE_MAXIMUM_44 = "ca-mb/mb479_school_taxes_over_credit_before_maximum_line_44"
LINE_44 = "ca-mb/mb479_school_taxes_over_credit_line_44"
LINE_46 = "ca-mb/mb479_seniors_rebate_base_amount_line_46"
LINE_47 = "ca-mb/mb479_seniors_rebate_income_over_base_line_47"
LINE_49 = "ca-mb/mb479_seniors_rebate_income_reduction_line_49"
LINE_50 = "ca-mb/mb479_seniors_rebate_before_days_line_50"
INCOME_LIMIT = "ca-mb/mb479_seniors_rebate_income_limit"
UNDER_LIMIT = "ca-mb/mb479_seniors_rebate_income_under_limit"
GATE = "ca-mb/mb479_seniors_rebate_income_gate"
BEFORE_CONDITIONS = "ca-mb/mb479_seniors_rebate_before_conditions"
AFTER_INCOME = "ca-mb/mb479_seniors_rebate_after_income_condition"
LINE_52 = "ca-mb/mb479_seniors_school_tax_rebate_line_52"
CENT = "ca-mb/cent_rounding"
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PARTS = (
    "mb479_line_44.yaml",
    "mb479_line_46.yaml",
    "mb479_line_47.yaml",
    "mb479_line_49.yaml",
    "mb479_line_50.yaml",
    "mb479_line_52.yaml",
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
    "mb479_line_8.yaml",
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    # Line 52 read line 7's checked "not a resident" answer, so line 7 and its answers are real too.
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
    "mb479_line_9_inputs.yaml",
    "mb479_line_9.yaml",
    *LINE_PARTS,
)
FEDERAL_FORM_NAMES = (
    "schedule_8",
    "schedule_5",
    "schedule_6",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)
EXPORTED = (
    "ca-mb/mb479_basic_credit_line_7",
    "ca-mb/mb479_basic_credit_spouse_line_9",
    "ca-mb/mb479_homeowners_affordability_credit_line_28",
    "ca-mb/mb479_age_credit_line_8",
    BEFORE_MAXIMUM_44,
    LINE_44,
    LINE_47,
    LINE_49,
    LINE_50,
    GATE,
    LINE_52,
    LINE_24,
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = "\n".join(
    ["form:", f"  name: {FORM_NAME}", "  required: true", "  exports:"]
    + [f"    - {identifier}" for identifier in EXPORTED]
    + ["capabilities: []", ""]
)


def _parts() -> Iterator[Path]:
    yield from form_parts(*FEDERAL_FORM_NAMES)
    for name in REAL_PARTS:
        yield MB_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Manitoba manifest of a test header, a form declaration and the
    real parts, every other namespace being the package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(_parts(), start=2):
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
    tmp_path: Path,
    birth_year: int | None = 1960,
    salary: str = "30000",
    partner: str | None = None,
    **given: str,
) -> Worksheet:
    """The worksheet of the form with a 365-day stay unless `days` is given."""
    kinds = manitoba_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    if partner is not None:
        artifacts.append(Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1))
        artifacts.append(Artifact(SPOUSE_NET_INCOME_LINE_4, D(partner)))
    identifiers = {"school": SCHOOL_TAXES, "days": DAYS}
    given = {"days": "365"} | given
    artifacts += [Artifact(kinds.kind(identifiers[key]), D(value)) for key, value in given.items()]
    (sheet,) = _service(tmp_path).compute(TaxCalculationRequest(CODE, 2025, tuple(artifacts)))[
        FORM_NAME
    ]
    return sheet


def _value(sheet: Worksheet, identifier: str) -> Decimal:
    kind = manitoba_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return D(sheet.get(kind).value)


def _figures(sheet: Worksheet) -> tuple[str, ...]:
    return tuple(
        str(_value(sheet, identifier))
        for identifier in (BEFORE_MAXIMUM_44, LINE_44, LINE_47, LINE_49, LINE_50, LINE_52)
    )


@pytest.mark.parametrize(
    ("salary", "partner", "school", "expected"),
    [
        # Line 6 is 30,000 - 265.00 = 29,735.00, under the base amount: lines 47 and 49 are 0.
        # School taxes 3,000 less line 26 (1,500) is 1,500, claimed as the maximum 235.
        ("30000", None, "3000", ("1500.00", "235.00", "0.00", "0.00", "235.00", "235.00")),
        # Line 6 is 50,000 - 465.00 = 49,535.00; line 47 9,535.00; 1% is 95.35; 235 - 95.35.
        ("50000", None, "3000", ("1500.00", "235.00", "9535.00", "95.35", "139.65", "139.65")),
        # School taxes 1,700 less 1,500 is 200.00, under the maximum, so it stays 200.00.
        ("30000", None, "1700", ("200.00", "200.00", "0.00", "0.00", "200.00", "200.00")),
        # Line 6 is 9,935.00 + 53,564 = 63,499.00: line 47 23,499.00, 1% is 234.99, 235 - 234.99.
        ("10000", "53564", "3000", ("1500.00", "235.00", "23499.00", "234.99", "0.01", "0.01")),
        # Line 6 is 63,500.00: line 49 is 235.00 and line 50 is 0.00.
        ("10000", "53565", "3000", ("1500.00", "235.00", "23500.00", "235.00", "0.00", "0.00")),
    ],
)
def test_lines_44_to_52_at_the_forms_figures(
    tmp_path: Path, salary: str, partner: str | None, school: str, expected: tuple[str, ...]
) -> None:
    sheet = _sheet(tmp_path, salary=salary, partner=partner, school=school)

    assert _figures(sheet) == expected


def test_the_income_gate_is_1_under_the_limit_and_0_at_the_limit(tmp_path: Path) -> None:
    under = _sheet(tmp_path / "under", salary="10000", partner="53564", school="3000")
    at_limit = _sheet(tmp_path / "at", salary="10000", partner="53565", school="3000")

    assert _value(under, GATE) == D(1)
    assert _value(at_limit, GATE) == D(0)


def test_line_52_is_line_50_times_line_24_rounded_once_to_the_cent(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, salary="50000", school="3000", days="182")

    # Line 24 is 182 / 365 = 0.50 to the cent; 139.65 x 0.50 = 69.825, so 69.83.
    assert str(_value(sheet, LINE_24)) == "0.50"
    assert str(_value(sheet, LINE_50)) == "139.65"
    assert str(_value(sheet, LINE_52)) == "69.83"


@pytest.mark.parametrize(
    ("birth_year", "school"),
    [
        (1961, "3000"),  # born after 1960: not 65 at the end of 2025
        (1970, "3000"),
        (None, "3000"),  # blank birth year is read as not 65
        (1960, "0"),  # no school taxes: line 44 is 0 by the form's own arithmetic
    ],
)
def test_a_condition_not_met_makes_line_52_0_00(
    tmp_path: Path, birth_year: int | None, school: str
) -> None:
    sheet = _sheet(tmp_path, birth_year=birth_year, school=school)

    assert str(_value(sheet, LINE_52)) == "0.00"


def _step(name: str, reference: str | None, **rest: Any) -> dict[str, Any]:
    head = {"name": name} | ({"reference": reference} if reference else {})
    return head | rest


EXPECTED_PARTS: dict[str, list[dict[str, Any]]] = {
    "mb479_line_44.yaml": [
        _step(
            "core/subtract_not_below_zero",
            None,
            title="School taxes over the homeowners credit before the maximum",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": LINE_22, "less": LINE_26},
            produces={"output": BEFORE_MAXIMUM_44},
        ),
        _step(
            "core/capped_amount",
            "44",
            title="School taxes over the homeowners credit",
            unit="ca/cad",
            params={"cap": "ca-mb/seniors_school_tax_rebate_maximum"},
            consumes={"base": BEFORE_MAXIMUM_44},
            produces={"output": LINE_44},
        ),
    ],
    "mb479_line_46.yaml": [
        _step(
            "core/credit_amount",
            "46",
            title="Base amount",
            unit="ca/cad",
            params={"amount": "ca-mb/seniors_school_tax_rebate_base_amount"},
            produces={"output": LINE_46},
        )
    ],
    "mb479_line_47.yaml": [
        _step(
            "core/subtract_not_below_zero",
            "47",
            title="Family income over the base amount",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": LINE_6, "less": LINE_46},
            produces={"output": LINE_47},
        )
    ],
    "mb479_line_49.yaml": [
        _step(
            "core/apply_rate",
            "49",
            title="Seniors school tax rebate income reduction",
            unit="ca/cad",
            params={"rate": "ca-mb/seniors_school_tax_rebate_rate"},
            consumes={"base": LINE_47},
            produces={"output": LINE_49},
        )
    ],
    "mb479_line_50.yaml": [
        _step(
            "core/subtract_not_below_zero",
            "50",
            title="Seniors school tax rebate before the days at address",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": LINE_44, "less": LINE_49},
            produces={"output": LINE_50},
        )
    ],
    "mb479_line_52.yaml": [
        _step(
            "core/credit_amount",
            None,
            title="Seniors school tax rebate family income limit",
            unit="ca/cad",
            params={"amount": "ca-mb/seniors_school_tax_rebate_income_limit"},
            produces={"output": INCOME_LIMIT},
        ),
        _step(
            "core/subtract_not_below_zero",
            None,
            title="Family income limit less family income",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": INCOME_LIMIT, "less": LINE_6},
            produces={"output": UNDER_LIMIT},
        ),
        _step(
            "core/amount_by_band",
            None,
            title="Multiplier that is 0 when family income is not less than the limit",
            unit="ca/cad",
            params={"table": "ca-mb/seniors_school_tax_rebate_income_gate"},
            consumes={"base": UNDER_LIMIT},
            produces={"output": GATE},
        ),
        _step(
            "core/multiply",
            None,
            title="Seniors school tax rebate before the conditions",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"multiplicand": LINE_50, "multiplier": LINE_24},
            produces={"output": BEFORE_CONDITIONS},
        ),
        _step(
            "core/multiply",
            None,
            title="Seniors school tax rebate after the family income condition",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"multiplicand": BEFORE_CONDITIONS, "multiplier": GATE},
            produces={"output": AFTER_INCOME},
        ),
        _step(
            "ca/count_by_conditions",
            None,
            title="Can claim the seniors school tax rebate",
            params={"conditions": "ca-mb/seniors_school_tax_rebate_conditions"},
            consumes={"counts": [AGE_65, "ca-mb/mb479_not_resident_line_7_checked"], "amounts": []},
            blank={"counts": "0"},
            produces={"output": CONDITIONS_52},
        ),
        _step(
            "core/times_count",
            "52",
            title="Seniors school tax rebate",
            unit="ca/cad",
            params={"rounding": CENT},
            consumes={"amount": AFTER_INCOME, "count": CONDITIONS_52},
            produces={"output": LINE_52},
        ),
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
        BEFORE_MAXIMUM_44,
        LINE_44,
        LINE_46,
        LINE_47,
        LINE_49,
        LINE_50,
        INCOME_LIMIT,
        UNDER_LIMIT,
        GATE,
        BEFORE_CONDITIONS,
        AFTER_INCOME,
        LINE_52,
    ):
        kind = manitoba_kinds().kind(identifier)

        assert isinstance(kind, AmountKind), identifier
        assert kind.identifier == identifier
        assert kind.value_type is Decimal
        assert non_negative(kind), identifier
