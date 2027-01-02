"""MB479 (2025) lines 1 to 5, column 2 "Your spouse or common-law partner", real parts.

Form text (Form MB479, CRA 5007-TC): "Line 5: Line 3 minus line 4 (if negative, enter "0")", and
line 60890: "If you and your spouse or common-law partner occupied separate principal residences for
medical reasons at the end of the year, do not complete lines 1 to 5 of column 2." Manitoba guide
5007-PC, "Your spouse or common-law partner died in 2025": "do not complete lines 1 to 5 in column
2." The partner's net income is Schedule 5's line 4, the UCCB and RDSP figures are Schedule 6's
lines 9 and 11.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_mb.support import (
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)
NET = "ca-mb/mb479_spouse_net_income_line_1_column_2"
LINE_5 = "ca-mb/mb479_family_income_column_2_line_5"
DIED = "ca-mb/mb479_spouse_died_column_2"
MEDICAL = "ca-mb/mb479_separate_residences_medical_line_60890"
# The partner count is line 9's step, which reads line 7's answers and so line 26's.
REAL_PARTS = (
    "mb479_column_2_inputs.yaml",
    "mb479_column_2_completed.yaml",
    "mb479_line_1_column_2.yaml",
    "mb479_line_2_column_2.yaml",
    "mb479_line_3_column_2.yaml",
    "mb479_line_4_column_2.yaml",
    "mb479_line_5_column_2.yaml",
    "mb479_lines_20_21_24_inputs.yaml",
    "mb479_line_22.yaml",
    "mb479_line_23.yaml",
    "mb479_line_24.yaml",
    "mb479_line_25.yaml",
    "mb479_line_26.yaml",
    "mb479_line_28.yaml",
    "mb479_line_7_inputs.yaml",
    "mb479_line_7.yaml",
    "mb479_line_9_inputs.yaml",
    "mb479_line_9.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-mb/mb479
      required: true
      exports:
        - ca-mb/mb479_spouse_net_income_line_1_column_2
        - ca-mb/mb479_family_income_column_2_line_5
        - ca-mb/mb479_basic_credit_line_7
        - ca-mb/mb479_basic_credit_spouse_line_9
        - ca-mb/mb479_homeowners_affordability_credit_line_28
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5", "schedule_6")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    for name in REAL_PARTS:
        yield MB_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _sheet(tmp_path: Path, partner: str, spouse: int = 1, **others: str) -> Worksheet:
    kinds = manitoba_kinds()
    names = {
        "died": DIED,
        "medical": MEDICAL,
        "repayments": "ca/cwb_spouse_uccb_and_rdsp_repayment_line_9",
        "income": "ca/cwb_spouse_uccb_and_rdsp_income_line_11",
    }
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("17000")),
        Artifact(kinds.kind("ca/spouse_or_common_law_partner_on_december_31"), spouse),
        Artifact(kinds.kind("ca/spouse_net_income_line_4"), D(partner)),
    ]
    for key, value in others.items():
        kind = kinds.kind(names[key])
        given.append(Artifact(kind, int(value) if isinstance(kind, CountKind) else D(value)))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-mb/mb479"]
    return sheet


def _lines(sheet: Worksheet) -> tuple[Decimal, Decimal]:
    kinds = manitoba_kinds()
    return D(sheet.get(kinds.kind(NET)).value), D(sheet.get(kinds.kind(LINE_5)).value)


@pytest.mark.parametrize(
    ("partner", "spouse", "others", "line_1", "line_5"),
    [
        ("20000", 1, {}, "20000", "20000"),
        ("-5000", 1, {}, "-5000", "0"),
        # Line 3 is 20,000 + 1,000 repayments, line 4 is 2,000 income.
        ("20000", 1, {"repayments": "1000", "income": "2000"}, "20000", "19000"),
        ("20000", 0, {"repayments": "1000", "income": "2000"}, "0", "0"),
        ("20000", 1, {"died": "1", "repayments": "1000"}, "0", "0"),
        ("20000", 1, {"medical": "1", "repayments": "1000"}, "0", "0"),
        ("20000", 1, {"died": "0", "medical": "0"}, "20000", "20000"),
    ],
)
def test_column_2_lines_1_and_5(
    tmp_path: Path,
    partner: str,
    spouse: int,
    others: dict[str, str],
    line_1: str,
    line_5: str,
) -> None:
    assert _lines(_sheet(tmp_path, partner, spouse, **others)) == (D(line_1), D(line_5))


@pytest.mark.parametrize(
    ("identifier", "signed"),
    [(NET, True), (LINE_5, False)],
)
def test_the_column_2_kinds_are_registered_amount_kinds(identifier: str, signed: bool) -> None:
    kind = manitoba_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind) is not signed


@pytest.mark.parametrize("identifier", [DIED, MEDICAL])
def test_the_column_2_answers_are_registered_counts(identifier: str) -> None:
    kind = manitoba_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
