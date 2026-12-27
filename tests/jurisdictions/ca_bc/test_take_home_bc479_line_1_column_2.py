"""BC479 (2025) line 1, column 2, the partner's net income, real parts.

Form text (Form BC479, CRA 5010-TC): "Line 1: Net income from line 23600 of the return (or the
amount you would have entered if the instructions on line 23600 said "if negative, show in
brackets")", column 2 "Your spouse or common-law partner". The figure is the one Schedule 5 line 4
asks for, so the step is a core/record_total over
`ca/schedule_5.spouse_net_income_line_4_if_spouse` and the form asks no input of its own. Signed,
as the form shows a negative in brackets; blank is read as 0.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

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
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_bc.catalog import BC479_SPOUSE_NET_INCOME_LINE_1_COLUMN_2
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_bc.support import (
    british_columbia_capabilities,
    british_columbia_kinds,
    british_columbia_packages,
    british_columbia_parameter_parsers,
    british_columbia_units,
)
from tests.kinds import non_negative

D = Decimal
BC_PARTS = Path(tax_engine.jurisdictions.ca_bc.__file__).parent / "manifests" / "2025"
LINE_PART = BC_PARTS / "bc479_line_1_column_2.yaml"
KIND = "ca-bc/bc479_spouse_net_income_line_1_column_2"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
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
      name: ca-bc/bc479
      required: true
      exports:
        - ca-bc/bc479_spouse_net_income_line_1_column_2
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"),
            encoding="utf-8",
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


def _line(tmp_path: Path, partner: str | None, spouse: int = 1) -> Decimal:
    kinds = british_columbia_kinds()
    given = [
        Artifact(EMPLOYMENT_INCOME, D("17000")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), spouse),
    ]
    if partner is not None:
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-BC"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-bc/bc479"]
    return sheet.get(BC479_SPOUSE_NET_INCOME_LINE_1_COLUMN_2).value


def test_line_1_column_2_is_the_partner_net_income(tmp_path: Path) -> None:
    assert _line(tmp_path, "20000") == D("20000")


def test_line_1_column_2_keeps_a_negative_net_income(tmp_path: Path) -> None:
    assert _line(tmp_path, "-5000") == D("-5000")


def test_line_1_column_2_is_0_with_a_partner_net_income_of_0(tmp_path: Path) -> None:
    assert _line(tmp_path, "0") == D("0")


def test_line_1_column_2_is_0_without_a_partner(tmp_path: Path) -> None:
    assert _line(tmp_path, "20000", spouse=0) == D("0")


def test_the_part_has_one_record_total_step_over_schedule_5_line_4() -> None:
    part: Any = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-bc/bc479"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/record_total"
    assert step["reference"] == "1 column 2"
    assert step["consumes"] == {"records": "ca/schedule_5.spouse_net_income_line_4_if_spouse"}
    assert step["produces"] == {"output": KIND}


def test_line_1_column_2_is_a_registered_signed_amount_kind() -> None:
    kind = british_columbia_kinds().kind(KIND)

    assert kind is BC479_SPOUSE_NET_INCOME_LINE_1_COLUMN_2
    assert isinstance(kind, AmountKind)
    assert not non_negative(kind)
