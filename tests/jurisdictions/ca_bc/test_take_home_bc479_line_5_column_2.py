"""BC479 (2025) line 5, column 2, the partner's adjusted net income, real parts.

Form text (Form BC479, CRA 5010-TC): "Line 5: Line 3 minus line 4 (if negative, enter "0")",
column 2 "Your spouse or common-law partner". The partner's UCCB and RDSP figures of lines 2 and 4
are not asked, so each is 0 and the line is one core/sum_not_below_zero step over the partner's
line 1, floored at 0 and rounded to the cent.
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
from tax_engine.jurisdictions.ca_bc.catalog import BC479_ADJUSTED_NET_INCOME_LINE_5_COLUMN_2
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
LINE_PART = BC_PARTS / "bc479_line_5_column_2.yaml"
KIND = "ca-bc/bc479_adjusted_net_income_line_5_column_2"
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
        - ca-bc/bc479_adjusted_net_income_line_5_column_2
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    yield BC_PARTS / "bc479_line_1_column_2.yaml"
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
    return sheet.get(BC479_ADJUSTED_NET_INCOME_LINE_5_COLUMN_2).value


def test_line_5_column_2_is_the_partner_net_income(tmp_path: Path) -> None:
    line = _line(tmp_path, "20000")

    assert line == D("20000.00")
    assert str(line) == "20000.00"


def test_line_5_column_2_is_floored_at_0_for_a_negative_net_income(tmp_path: Path) -> None:
    line = _line(tmp_path, "-5000")

    assert line == D("0.00")
    assert str(line) == "0.00"


def test_the_part_has_one_sum_not_below_zero_step_over_line_1_column_2() -> None:
    part: Any = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-bc/bc479"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/sum_not_below_zero"
    assert step["reference"] == "5 column 2"
    assert step["params"] == {"rounding": "ca-bc/cent_rounding"}
    assert step["consumes"] == {"parts": ["ca-bc/bc479_spouse_net_income_line_1_column_2"]}
    assert step["produces"] == {"output": KIND}


def test_line_5_column_2_is_a_registered_non_negative_amount_kind() -> None:
    kind = british_columbia_kinds().kind(KIND)

    assert kind is BC479_ADJUSTED_NET_INCOME_LINE_5_COLUMN_2
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
