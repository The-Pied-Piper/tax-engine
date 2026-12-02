"""Test support: the real Ontario take-home return with Form T2222 and the northern residents
marginal rate form imported.

No province manifest imports `ca/t2222` or `ca/take_home_marginal_rates_northern_residents` yet
(the territory tickets do), so a test of the form composes its own manifest: the real Ontario
manifest folder, copied to a temporary folder that stands in for the Ontario package's manifests,
with the two forms added to its imports. Ontario supplies the provincial tax the federal T1 form
reads, so the federal marginal rate form runs as it does in a return; every other root, and every
dataset, is the real one.
"""

from __future__ import annotations

import shutil
from decimal import Decimal
from pathlib import Path
from typing import Any

import tax_engine.jurisdictions.ca_on
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import JURISDICTIONS, parameter_parsers, units
from tests.capabilities import bundled_capabilities
from tests.kinds import bundled_kinds
from tests.t2222_support import days

D = Decimal
CODE = JurisdictionCode("CA-ON")
FORM = "ca/take_home_marginal_rates_northern_residents"
ONTARIO_MANIFESTS = Path(tax_engine.jurisdictions.ca_on.__file__).parent / "manifests" / "2025"
ADDED_IMPORTS = f"  - ca/t2222\n  - {FORM}\n"


def northern_service(tmp_path: Path) -> TaxComputationService:
    """The engine over the Ontario manifest folder with `ca/t2222` and the northern residents
    marginal rate form added to its imports."""
    folder = tmp_path / "manifests" / "2025"
    shutil.copytree(ONTARIO_MANIFESTS, folder)
    header = folder / "manifest.yaml"
    header.write_text(header.read_text(encoding="utf-8") + ADDED_IMPORTS, encoding="utf-8")
    roots = {**JURISDICTIONS.roots(), Namespace("ca-on"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, bundled_kinds(), units()),
        YamlParameterSource(JURISDICTIONS.roots(), parameter_parsers(), units()),
        bundled_capabilities(),
    )


def northern_worksheets(
    tmp_path: Path, salary: str, line_1_days: int = 365, line_2_days: int = 365
) -> dict[str, tuple[Worksheet, ...]]:
    """Every worksheet of the composition for a salary and the days of T2222 lines 1 and 2."""
    given: tuple[Artifact[Any], ...] = days(line_1_days, line_2_days)
    request = TaxCalculationRequest(CODE, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)), *given))
    return northern_service(tmp_path).compute(request)


def northern_sheet(sheets: dict[str, tuple[Worksheet, ...]]) -> Worksheet:
    """The one worksheet of the northern residents marginal rate form."""
    (sheet,) = sheets[FORM]
    return sheet
