"""AB428 (2025) line 25, the credits subtotal, as the Alberta take-home manifest parts wire it.

Form text (Form AB428, CRA 5009-c-25e.txt): "Line 25: Add lines 16, 17, 20, 23, and 24." Lines 17,
20 and 23 are blank-or-0 without a birth year, a partner net income and a dependant net income, so
only line 16, the basic personal amount (22,323.00), contributes; a partner net income adds line 20,
the spouse or common-law partner amount, and a dependant net income adds line 23, the amount for an
eligible dependant. Line 24 is not built.

The manifest parts are loaded from the package. The header and the form's exports are made up
here, because the shared scaffold owns them. Alberta is not yet listed in the registrations, so
the service is built here over the Alberta package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_ab
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ab.catalog import AB428_CREDITS_SUBTOTAL_LINE_25
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_ab.support import (
    alberta_capabilities,
    alberta_kinds,
    alberta_packages,
    alberta_parameter_parsers,
    alberta_units,
)

D = Decimal
PARTS_PATH = Path(tax_engine.jurisdictions.ca_ab.__file__).parent / "manifests" / "2025"

FEDERAL_FORM_NAMES = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
    "schedule_9",
)
AGE_PARTS = (
    "ab428_line_17_worksheet_lines_1_to_3.yaml",
    "ab428_line_17_worksheet_lines_4_to_7.yaml",
    "ab428_line_17.yaml",
    "ab428_line_18.yaml",
    "ab428_line_19.yaml",
    "ab428_line_20.yaml",
    "ab428_line_21.yaml",
    "ab428_line_22.yaml",
    "ab428_line_23.yaml",
    "ab428_line_23_claim_check.yaml",
)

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
        - ca-ab/basic_personal_amount
        - ca-ab/ab428_age_amount_line_17
        - ca-ab/ab428_spouse_amount_line_20
        - ca-ab/ab428_eligible_dependant_amount_line_23
        - ca-ab/ab428_credits_subtotal_line_25
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    (folder / "02_ab428_line_16.yaml").write_text(
        (PARTS_PATH / "ab428_line_16.yaml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    extra = [
        *form_parts(*FEDERAL_FORM_NAMES),
        *(PARTS_PATH / name for name in AGE_PARTS),
    ]
    for number, found in enumerate(extra):
        (folder / f"02a_{number:02d}_{found.name}").write_text(
            found.read_text(encoding="utf-8"), encoding="utf-8"
        )
    (folder / "03_ab428_line_25.yaml").write_text(
        (PARTS_PATH / "ab428_line_25.yaml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    roots = {**alberta_packages().roots(), Namespace("ca-ab"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, alberta_kinds(), alberta_units()),
        YamlParameterSource(
            alberta_packages().roots(), alberta_parameter_parsers(), alberta_units()
        ),
        alberta_capabilities(),
    )


def line_25(
    tmp_path: Path, salary: str, partner: str | None = None, dependant: str | None = None
) -> Decimal:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if dependant is not None:
        kind = alberta_kinds().kind("ca/eligible_dependant_net_income_line_4")
        given.append(Artifact(kind, D(dependant)))
    if partner is not None:
        given.append(Artifact(alberta_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(alberta_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-AB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ab/ab428_credits"]
    return sheet.get(AB428_CREDITS_SUBTOTAL_LINE_25).value


@pytest.mark.parametrize("salary", ["20000", "200000"])
def test_line_25_is_line_16_alone_with_no_partner_net_income(tmp_path: Path, salary: str) -> None:
    assert line_25(tmp_path, salary) == D("22323.00")


@pytest.mark.parametrize(
    ("partner", "total"), [("0", "44646.00"), ("5000", "39646.00"), ("30000", "22323.00")]
)
def test_line_25_adds_the_spouse_amount_of_line_20(
    tmp_path: Path, partner: str, total: str
) -> None:
    assert line_25(tmp_path, "70000", partner) == D(total)


@pytest.mark.parametrize(
    ("dependant", "total"), [("0", "44646.00"), ("5000", "39646.00"), ("30000", "22323.00")]
)
def test_line_25_adds_the_eligible_dependant_amount_of_line_23(
    tmp_path: Path, dependant: str, total: str
) -> None:
    assert line_25(tmp_path, "70000", dependant=dependant) == D(total)
