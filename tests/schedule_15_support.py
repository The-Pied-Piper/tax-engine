"""Test support: an engine composed of the federal form Schedule 15 alone.

No province manifest imports `ca/schedule_15` yet (the T1 line 37 ticket does), so a test of the
form composes its own manifest: a test-only header that imports `ca/schedule_15`. The header is
written to a temporary folder that stands in for the Ontario package's manifests, as the T2222
tests do; every other root, and every dataset, is the real one.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.registrations import JURISDICTIONS, parameter_parsers, units
from tests.capabilities import bundled_capabilities
from tests.kinds import bundled_kinds

D = Decimal
CODE = JurisdictionCode("CA-ON")
FORM = "ca/schedule_15"

HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: {year}
    outputs: []
    capabilities: []
    inputs: []
    imports:
      - ca/schedule_15
    """)


def schedule_15(tmp_path: Path, year: int, **given: str) -> Worksheet:
    """The one Schedule 15 worksheet for a tax year and starting figures, by kind name without the
    `ca/fhsa_` prefix (the maximum participation period answer is a count)."""
    folder = tmp_path / "manifests" / str(year)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "manifest.yaml").write_text(HEADER.format(year=year), encoding="utf-8")
    roots = {**JURISDICTIONS.roots(), Namespace("ca-on"): tmp_path}
    service = TaxComputationService(
        YamlJurisdictionSource(roots, bundled_kinds(), units()),
        YamlParameterSource(JURISDICTIONS.roots(), parameter_parsers(), units()),
        bundled_capabilities(),
    )
    kinds = bundled_kinds()
    starting: list[Artifact[Any]] = []
    for name, text in given.items():
        kind = kinds.kind(f"ca/fhsa_{name}")
        starting.append(Artifact(kind, int(text) if kind.value_type is int else D(text)))
    (sheet,) = service.compute(TaxCalculationRequest(CODE, year, tuple(starting)))[FORM]
    return sheet


def line(sheet: Worksheet, name: str) -> Decimal:
    """The value of an amount of the worksheet, by kind name without the `ca/fhsa_` prefix."""
    value = sheet.get(bundled_kinds().kind(f"ca/fhsa_{name}")).value
    assert isinstance(value, Decimal)
    return value
