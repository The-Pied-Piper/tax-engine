"""NB428 (2025) line 13, the spouse or common-law partner amount.

Form text (Form NB428, CRA 5004-C): "Line 13 and line 58120: Line 11 minus line 12 (if negative,
enter "0") (maximum $10,499) =". Built as NL428 line 23 is: line 11 less line 12, not below 0, then
the lesser of that and the printed maximum. A blank line 12 (no partner net income) is no claim, so
line 13 is blank.


Hand-computed: net income 0 gives 11,550.00 less 0, held to the maximum 10,499.00; 1,051.00 gives
10,499.00; 5,000.00 gives 6,550.00; 11,550.00 and more gives 0.00; a loss of 500.00 gives 12,050.00,
held to 10,499.00.

The real parts are composed beside a test-local header and form declaration, because the shared
scaffold owns them.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nb.catalog import NB428_SPOUSE_AMOUNT_LINE_13
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_capabilities,
    new_brunswick_kinds,
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
    new_brunswick_units,
)

D = Decimal
NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
FEDERAL_FORM_NAMES = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
    "schedule_9",
)
NB_PART_NAMES = ("nb428_line_11.yaml", "nb428_line_12.yaml", "nb428_line_13.yaml")

HEADER = dedent("""\
    jurisdiction: CA-NB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nb/nb428
      required: true
      exports:
        - ca-nb/nb428_spouse_amount_line_13
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    for form in FEDERAL_FORM_NAMES:
        yield from form_parts(form)
    for name in NB_PART_NAMES:
        yield NB_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary New Brunswick manifest of a test header, a form declaration
    and the real part files, every other namespace being the package list's own."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, found in enumerate(dict.fromkeys(_part_files()), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**new_brunswick_packages().roots(), Namespace("ca-nb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, new_brunswick_kinds(), new_brunswick_units()),
        YamlParameterSource(
            new_brunswick_packages().roots(),
            new_brunswick_parameter_parsers(),
            new_brunswick_units(),
        ),
        new_brunswick_capabilities(),
    )


def _value(tmp_path: Path, partner: str | None) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(
            Artifact(new_brunswick_kinds().kind("ca/spouse_net_income_line_4"), D(partner))
        )
        given.append(
            Artifact(
                new_brunswick_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1
            )
        )
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nb/nb428"]
    artifact = sheet.get(NB428_SPOUSE_AMOUNT_LINE_13)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize(
    ("partner", "amount"),
    [
        ("0", "10499.00"),
        ("1051", "10499.00"),
        ("5000", "6550.00"),
        ("11550", "0.00"),
        ("20000", "0.00"),
        ("-500", "10499.00"),
    ],
)
def test_line_13_is_line_11_less_line_12_held_to_the_printed_maximum(
    tmp_path: Path, partner: str, amount: str
) -> None:
    assert _value(tmp_path, partner) == D(amount)


def test_line_13_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    assert _value(tmp_path, None) is None
