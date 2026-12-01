"""NT428 (2025) line 10, the age amount, over the optional year of birth (`ca/birth_year`).

Form text (Form NT428, CRA 5012-C): "Line 10 and line 58080: Age amount (if you were born in 1960
or earlier) (use Worksheet NT428) (maximum $8,727)". Worksheet NT428 (CRA 5012-D), "Line 58080 -
Age amount": "$45,522 or less, enter $8,727 ... $103,702 or more, enter "0"", otherwise line 1
maximum 8,727.00; line 2 amount from line 23600; line 3 income threshold 45,522.00; line 4 line 2
minus line 3 (if negative, enter "0"); line 5 rate 15%; line 6 line 4 times line 5; line 7 line 1
minus line 6 (if negative, enter "0"). A request that leaves the year out is not born in 1960 or
earlier: line 10 is 0.00. Built as New Brunswick's line 10 is; real parts.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_capabilities,
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
MAXIMUM = D("8727")
THRESHOLD = D("45522")
UPPER_LIMIT = D("103702")
IDENTIFIER = "ca-nt/nt428_age_amount_line_10"
LINE_2 = "ca-nt/worksheet_nt428_age_amount_net_income_line_2"
LINE_4 = "ca-nt/worksheet_nt428_age_amount_line_4"
LINE_6 = "ca-nt/worksheet_nt428_age_amount_line_6"
LINE_7 = "ca-nt/worksheet_nt428_age_amount_line_7"
FEDERAL_FORM_NAMES = (
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)
NT_PART_NAMES = (
    "nt428_credits_line_10_worksheet_lines_1_to_3.yaml",
    "nt428_credits_line_10_worksheet_lines_4_to_7.yaml",
    "nt428_credits_line_10.yaml",
)

FORM = f"""\
form:
  name: ca-nt/nt428_credits
  required: true
  exports:
    - {IDENTIFIER}
capabilities: []
"""

HEADER = dedent("""\
    jurisdiction: CA-NT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    yield from form_parts(*FEDERAL_FORM_NAMES)
    for name in NT_PART_NAMES:
        yield NT_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Northwest Territories manifest of a test header
    and the real part files, every other namespace being the package list's own. The header is
    made up here, because the shared scaffold owns it."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, found in enumerate(_part_files(), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**northwest_territories_packages().roots(), Namespace("ca-nt"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, northwest_territories_kinds(), northwest_territories_units()),
        YamlParameterSource(
            northwest_territories_packages().roots(),
            northwest_territories_parameter_parsers(),
            northwest_territories_units(),
        ),
        northwest_territories_capabilities(),
    )


def _sheet(tmp_path: Path, salary: str, year: int | None = None) -> Any:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if year is not None:
        given.append(Artifact(BIRTH_YEAR, year))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nt/nt428_credits"]
    return sheet


def _value(sheet: Any, identifier: str) -> Decimal:
    return D(sheet.get(northwest_territories_kinds().kind(identifier)).value)


@pytest.mark.parametrize(
    ("salary", "line_2", "line_4", "line_6", "line_7"),
    [
        ("20000", "20000.00", "0.00", "0.00", "8727.00"),
        ("30000", "30000.00", "0.00", "0.00", "8727.00"),
        ("70000", "70000.00", "24478.00", "3671.70", "5055.30"),
    ],
)
def test_born_1950_worksheet_lines_and_line_10(
    tmp_path: Path, salary: str, line_2: str, line_4: str, line_6: str, line_7: str
) -> None:
    sheet = _sheet(tmp_path, salary, 1950)

    assert _value(sheet, LINE_2) == D(line_2)
    assert _value(sheet, LINE_4) == D(line_4)
    assert _value(sheet, LINE_6) == D(line_6)
    assert _value(sheet, LINE_7) == D(line_7)
    assert _value(sheet, IDENTIFIER) == D(line_7)


def test_born_1958_cpp_applies_and_the_age_amount_reads_net_income_after_the_cpp_deduction(
    tmp_path: Path,
) -> None:
    # Age 67: CPP applies. $70,000 less the enhanced CPP deduction of 1.00% of
    # (70,000 - 3,500) = 665.00 is net income 69,335.00 (T1 23600).
    sheet = _sheet(tmp_path, "70000", 1958)

    assert _value(sheet, LINE_2) == D("69335.00")
    assert _value(sheet, LINE_4) == D("23813.00")
    assert _value(sheet, LINE_6) == D("3571.95")
    assert _value(sheet, IDENTIFIER) == D("5155.05")


@pytest.mark.parametrize("salary", ["20000", "30000", "70000"])
@pytest.mark.parametrize("year", [1961, 1990, None])
def test_line_10_is_zero_when_born_1961_or_later_or_the_year_is_left_out(
    tmp_path: Path, salary: str, year: int | None
) -> None:
    assert _value(_sheet(tmp_path, salary, year), IDENTIFIER) == D("0.00")


@pytest.mark.parametrize(
    ("year", "expected"), [(1950, "8727.00"), (1960, "8727.00"), (1961, "0.00")]
)
def test_line_10_cutoff_year_is_born_in_1960_or_earlier(
    tmp_path: Path, year: int, expected: str
) -> None:
    assert _value(_sheet(tmp_path, "20000", year), IDENTIFIER) == D(expected)


def test_line_10_is_the_maximum_at_and_just_above_the_threshold(tmp_path: Path) -> None:
    # Born 1950 has no CPP, so net income is the salary.
    at = _sheet(tmp_path, str(THRESHOLD), 1950)
    above = _sheet(tmp_path, str(THRESHOLD + 1), 1950)

    assert _value(at, LINE_4) == D("0.00")
    assert _value(at, IDENTIFIER) == MAXIMUM
    assert _value(above, LINE_4) == D("1.00")
    assert _value(above, IDENTIFIER) == D("8726.85")


def test_line_10_is_zero_at_and_just_below_the_upper_limit(tmp_path: Path) -> None:
    # "$103,702 or more, enter 0": the same result as the worksheet arithmetic.
    at = _sheet(tmp_path, str(UPPER_LIMIT), 1950)
    below = _sheet(tmp_path, str(UPPER_LIMIT - 1), 1950)

    assert _value(at, LINE_7) == D("0.00")
    assert _value(at, IDENTIFIER) == D("0.00")
    assert _value(below, LINE_4) == D("58179.00")
    assert _value(below, IDENTIFIER) == D("0.15")


def test_line_10_is_zero_far_above_the_upper_limit(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "150000", 1950)

    assert _value(sheet, LINE_4) == D("104478.00")
    assert _value(sheet, LINE_7) == D("0.00")
    assert _value(sheet, IDENTIFIER) == D("0.00")
