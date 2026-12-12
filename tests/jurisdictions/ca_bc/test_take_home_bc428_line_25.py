"""BC428 (2025) line 25, the credits subtotal, as the BC take-home manifest parts wire it.

Form text (Form BC428, CRA 5010-C, read 2026-11-14): "Line 25: Add lines 16, 17, 20, 23 and 24."
Line 24 (the caregiver amount) is not built. A salary-only single
filer under 65 has no age amount and gives no partner net income, so only line 16, the basic
personal amount (12,932.00), contributes, at every salary; a partner net income adds line 20, the
spouse or common-law partner amount, and a dependant net income adds line 23, the amount for an
eligible dependant, each read as 0 where it is blank. Alberta's line 25 is the
analogue (`ab428_line_25.yaml`). The figures are hand-computed from the printed form (not a CRA
example).

The manifest parts are loaded from the package. The header and the form's exports are made up here,
because the shared scaffold owns them. The service is built here over the British Columbia package
list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_bc
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_bc.catalog import BC428_SUBTOTAL_LINE_25
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_bc.support import (
    british_columbia_capabilities,
    british_columbia_kinds,
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)

D = Decimal
PARTS_PATH = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
LINE_PART = PARTS_PATH / "bc428_line_25.yaml"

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
    "bc428_line_17_worksheet_lines_1_to_3.yaml",
    "bc428_line_17_worksheet_lines_4_to_7.yaml",
    "bc428_line_17.yaml",
    "bc428_line_18.yaml",
    "bc428_line_19.yaml",
    "bc428_line_20.yaml",
    "bc428_line_21.yaml",
    "bc428_line_22.yaml",
    "bc428_line_23.yaml",
)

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
        - ca-bc/basic_personal_amount
        - ca-bc/bc428_age_amount_line_17
        - ca-bc/bc428_spouse_amount_line_20
        - ca-bc/bc428_eligible_dependant_amount_line_23
        - ca-bc/bc428_subtotal_line_25
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    (folder / "02_bc428_line_16.yaml").write_text(
        (PARTS_PATH / "bc428_line_16.yaml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    extra = [
        *form_parts(*FEDERAL_FORM_NAMES),
        *(PARTS_PATH / name for name in AGE_PARTS),
    ]
    for number, found in enumerate(extra):
        (folder / f"02a_{number:02d}_{found.name}").write_text(
            found.read_text(encoding="utf-8"), encoding="utf-8"
        )
    (folder / "03_bc428_line_25.yaml").write_text(
        LINE_PART.read_text(encoding="utf-8"), encoding="utf-8"
    )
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


def line_25(
    tmp_path: Path, salary: str, partner: str | None = None, dependant: str | None = None
) -> Decimal:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if partner is not None:
        given.append(
            Artifact(british_columbia_kinds().kind("ca/spouse_net_income_line_4"), D(partner))
        )
        given.append(
            Artifact(
                british_columbia_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1
            )
        )
    if dependant is not None:
        given.append(
            Artifact(
                british_columbia_kinds().kind("ca/eligible_dependant_net_income_line_4"),
                D(dependant),
            )
        )
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-bc/bc428"]
    return sheet.get(BC428_SUBTOTAL_LINE_25).value


@pytest.mark.parametrize("salary", ["17000", "200000"])
def test_line_25_is_line_16_alone_with_no_partner_net_income(tmp_path: Path, salary: str) -> None:
    assert line_25(tmp_path, salary) == D("12932.00")


@pytest.mark.parametrize(
    ("partner", "total"),
    [("0", "24005.00"), ("1108", "24005.00"), ("5000", "20113.00"), ("13000", "12932.00")],
)
def test_line_25_adds_the_spouse_amount_of_line_20(
    tmp_path: Path, partner: str, total: str
) -> None:
    assert line_25(tmp_path, "70000", partner) == D(total)


@pytest.mark.parametrize(
    ("dependant", "total"),
    [("0", "24005.00"), ("5000", "20113.00"), ("13000", "12932.00")],
)
def test_line_25_adds_the_dependant_amount_of_line_23(
    tmp_path: Path, dependant: str, total: str
) -> None:
    assert line_25(tmp_path, "70000", dependant=dependant) == D(total)
