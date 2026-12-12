"""NL428 (2025) line 19, the spouse's or common-law partner's net income.

Form text (Form NL428, CRA 5001-c-25e.txt): "Line 19: Your spouse's or common-law partner's net
income from line 23600 of their return". It is the figure Schedule 5 line 4 asks for, so line 19
reads Schedule 5's export (`ca/schedule_5.spouse_net_income_line_4_if_spouse`) and never asks
again. It is
signed, and a request that gives no figure leaves it blank.

The manifest part is loaded from the package, beside the real Schedule 5 and the T1 forms it reads.
The header and the form's export are made up here, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_nl
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_nl.catalog import NL428_SPOUSE_NET_INCOME_LINE_19
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nl.support import (
    newfoundland_capabilities,
    newfoundland_kinds,
    newfoundland_packages,
    newfoundland_parameter_parsers,
    newfoundland_units,
)

D = Decimal
PARTS = Path(tax_engine.jurisdictions.ca_nl.__file__).parent / "manifests" / "2025"
LINE_PART = PARTS / "nl428_credits_line_19.yaml"
FORM = "ca-nl/nl428_credits"
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
FEDERAL_FORMS = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
    "schedule_9",
)

HEADER = dedent("""\
    jurisdiction: CA-NL
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - ca-nl/nl428_spouse_net_income_line_19
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    federal = [part for name in FEDERAL_FORMS for part in form_parts(name)]
    for number, part in enumerate(dict.fromkeys(federal)):
        (folder / f"00_{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    (folder / "01_form.yaml").write_text(FORM_PART, encoding="utf-8")
    (folder / "02_line_19.yaml").write_text(LINE_PART.read_text(encoding="utf-8"), encoding="utf-8")
    roots = {**newfoundland_packages().roots(), Namespace("ca-nl"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, newfoundland_kinds(), newfoundland_units()),
        YamlParameterSource(
            newfoundland_packages().roots(),
            newfoundland_parameter_parsers(),
            newfoundland_units(),
        ),
        newfoundland_capabilities(),
    )


def line_19(tmp_path: Path, partner: str | None, spouse: int = 1) -> Decimal | None:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if partner is not None:
        given.append(Artifact(newfoundland_kinds().kind(PARTNER), D(partner)))
        given.append(Artifact(newfoundland_kinds().kind(SPOUSE), spouse))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NL"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM]
    artifact = sheet.get(NL428_SPOUSE_NET_INCOME_LINE_19)
    return None if artifact.is_blank else artifact.value


@pytest.mark.parametrize("partner", ["0", "20000.50", "-500"])
def test_line_19_is_the_partner_net_income_schedule_5_holds(tmp_path: Path, partner: str) -> None:
    assert line_19(tmp_path, partner) == D(partner)


def test_line_19_is_blank_when_no_partner_net_income_is_given(tmp_path: Path) -> None:
    assert line_19(tmp_path, None) is None


def test_line_19_is_blank_when_the_spouse_answer_is_not_1(tmp_path: Path) -> None:
    assert line_19(tmp_path, "5000", spouse=0) is None
