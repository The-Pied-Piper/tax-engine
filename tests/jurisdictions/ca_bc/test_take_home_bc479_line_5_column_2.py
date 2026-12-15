"""BC479 (2025) line 5, column 2, the partner's adjusted net income, real parts.

Form text (Form BC479, CRA 5010-TC): "Line 5: Line 3 minus line 4 (if negative, enter "0")",
column 2 "Your spouse or common-law partner". One core/subtract_not_below_zero step: line 3 (the
partner's line 1 plus line 2) less line 4, floored at 0 and rounded to the cent. The test composes
lines 1 to 4 of column 2 too: the partner's UCCB and RDSP figures are Schedule 6's inputs
(lines 9 and 11, column 2), counted only for a filer who had a partner on December 31.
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
    yield from form_parts("schedule_6")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    yield BC_PARTS / "bc479_line_1_column_2.yaml"
    yield BC_PARTS / "bc479_spouse_or_common_law_partner.yaml"
    yield BC_PARTS / "bc479_line_2_column_2.yaml"
    yield BC_PARTS / "bc479_line_3_column_2.yaml"
    yield BC_PARTS / "bc479_line_4_column_2.yaml"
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


def _line(
    tmp_path: Path,
    partner: str | None,
    spouse: int = 1,
    repayments: str | None = None,
    income: str | None = None,
) -> Decimal:
    kinds = british_columbia_kinds()
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("17000")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), spouse),
    ]
    if partner is not None:
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)))
    if repayments is not None:
        given.append(
            Artifact(kinds.kind("ca/cwb_spouse_uccb_and_rdsp_repayment_line_9"), D(repayments))
        )
    if income is not None:
        given.append(Artifact(kinds.kind("ca/cwb_spouse_uccb_and_rdsp_income_line_11"), D(income)))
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


def test_line_5_column_2_adds_the_repayments_and_takes_off_the_income(tmp_path: Path) -> None:
    # Line 3 is 20,000 + 1,000 repayments, line 4 is 2,000 income: 19,000.00.
    line = _line(tmp_path, "20000", repayments="1000", income="2000")

    assert line == D("19000.00")


def test_the_partner_figures_count_only_for_a_filer_with_a_partner(tmp_path: Path) -> None:
    assert _line(tmp_path, "20000", spouse=0, repayments="1000", income="2000") == D("0.00")


def test_line_5_column_2_is_floored_at_0_when_line_4_is_above_line_3(tmp_path: Path) -> None:
    assert _line(tmp_path, "1000", income="5000") == D("0.00")


def test_the_part_has_one_subtract_not_below_zero_step_over_line_3_and_line_4_column_2() -> None:
    part: Any = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-bc/bc479"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/subtract_not_below_zero"
    assert step["reference"] == "5 column 2"
    assert step["params"] == {"rounding": "ca-bc/cent_rounding"}
    assert step["consumes"] == {
        "amount": "ca-bc/bc479_spouse_income_with_repayments_line_3_column_2",
        "less": "ca-bc/bc479_spouse_uccb_rdsp_income_line_4_column_2",
    }
    assert step["produces"] == {"output": KIND}


def test_line_5_column_2_is_a_registered_non_negative_amount_kind() -> None:
    kind = british_columbia_kinds().kind(KIND)

    assert kind is BC479_ADJUSTED_NET_INCOME_LINE_5_COLUMN_2
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
