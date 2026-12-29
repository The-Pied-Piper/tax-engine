"""Test support: an engine composed of the federal forms Form T2222 reads, with or without T2222.

No province manifest imports `ca/t2222` yet (the territory tickets do), so a test of the form
composes its own manifest: a test-only header that imports the T1 forms and Schedule 8 (which give
the net income of T1 line 23600) and, when asked, `ca/t2222`. The header is written to a temporary
folder that stands in for the Ontario package's manifests, as the Alberta tests do for their own
composition; every other root, and every dataset, is the real one.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import yaml

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import JURISDICTIONS, parameter_parsers, units
from tests.capabilities import bundled_capabilities
from tests.federal_forms import FEDERAL_FORMS
from tests.kinds import bundled_kinds

D = Decimal
CODE = JurisdictionCode("CA-ON")
FORM = "ca/t2222"
T1_FORM = "ca/t1_taxable_income"
T1_DEDUCTIONS_FORM = "ca/t1_deductions_from_net_income"

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    inputs: []
    imports:
      - ca/t1_employment_income
      - ca/t1_taxable_income
      - ca/t1_deductions_from_net_income
      - ca/t1_lines_copied_by_provinces
      - ca/schedule_7
      - ca/schedule_15
      - ca/schedule_8
    """)


def t2222_service(tmp_path: Path, *, with_t2222: bool = True) -> TaxComputationService:
    """The engine over a made-up Ontario manifest that imports the T1 forms, Schedule 8 and, unless
    `with_t2222` is false, `ca/t2222`."""
    header = HEADER + ("  - ca/t2222\n" if with_t2222 else "")
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "manifest.yaml").write_text(header, encoding="utf-8")
    roots = {**JURISDICTIONS.roots(), Namespace("ca-on"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, bundled_kinds(), units()),
        YamlParameterSource(JURISDICTIONS.roots(), parameter_parsers(), units()),
        bundled_capabilities(),
    )


def worksheets(
    tmp_path: Path,
    salary: str,
    *given: Artifact[Any],
    with_t2222: bool = True,
) -> dict[str, tuple[Worksheet, ...]]:
    """Every worksheet of the composition for a salary and any other starting artifacts."""
    request = TaxCalculationRequest(CODE, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)), *given))
    return t2222_service(tmp_path, with_t2222=with_t2222).compute(request)


def kind(identifier: str) -> ArtifactKind[Any]:
    """The registered kind of an identifier; raises when no catalog declares it."""
    return bundled_kinds().kind(identifier)


def days(line_1: int, line_2: int = 0) -> tuple[Artifact[Any], ...]:
    """The starting artifacts for the days of T2222 lines 1 and 2."""
    return (
        Artifact(kind("ca/t2222_line_1_days"), line_1),
        Artifact(kind("ca/t2222_line_2_days"), line_2),
    )


def zone_b_days(line_6: int, line_7: int = 0) -> tuple[Artifact[Any], ...]:
    """The starting artifacts for the days of T2222 lines 6 and 7 (Zone B)."""
    return (
        Artifact(kind("ca/t2222_line_6_days"), line_6),
        Artifact(kind("ca/t2222_line_7_days"), line_7),
    )


def amount(identifier: str, figure: str) -> Artifact[Any]:
    """A starting amount for an input line, for example `ca/t2222_line_4`."""
    return Artifact(kind(identifier), D(figure))


def t2222(sheets: dict[str, tuple[Worksheet, ...]]) -> Worksheet:
    """The one T2222 worksheet of a computation."""
    (sheet,) = sheets[FORM]
    return sheet


def t1(sheets: dict[str, tuple[Worksheet, ...]]) -> Worksheet:
    """The one worksheet of the T1 deductions from net income (lines 25500 to 26000)."""
    (sheet,) = sheets[T1_DEDUCTIONS_FORM]
    return sheet


def t1_income(sheets: dict[str, tuple[Worksheet, ...]]) -> Worksheet:
    """The one worksheet of the T1 taxable income form (net income, line 23600)."""
    (sheet,) = sheets[T1_FORM]
    return sheet


def figure(sheet: Worksheet, identifier: str) -> Decimal:
    """The value of an amount on a worksheet."""
    value = sheet.get(kind(identifier)).value
    assert isinstance(value, Decimal)
    return value


def load_part(name: str) -> dict[str, Any]:
    """A part file of the federal `t2222` form, as loaded YAML."""
    loaded: dict[str, Any] = yaml.safe_load(
        (FEDERAL_FORMS / "t2222" / name).read_text(encoding="utf-8")
    )
    return loaded


def steps(name: str) -> list[dict[str, Any]]:
    """The steps of a line part of `t2222`, without their titles; the part is of form `ca/t2222`."""
    part = load_part(name)
    assert part["form"] == {"name": "ca/t2222"}
    return [{k: v for k, v in step.items() if k != "title"} for step in part["capabilities"]]
