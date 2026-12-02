"""The Nunavut package list and the registries built over it.

Nunavut's tests build their own package list (core, federal, Nunavut) here and take their kinds
and capabilities from it; the full return is tested over the registered list
(`tax_engine.registrations.JURISDICTIONS`). Each registry is built once per test process; never
register into one.
"""

from functools import cache
from pathlib import Path

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nu
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.registry import Namespace
from tax_engine.domain.unit import UnitRegistry


@cache
def nunavut_packages() -> JurisdictionPackages:
    """The packages a Nunavut return needs: core, federal and Nunavut."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_nu,
        )
    )


@cache
def nunavut_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Nunavut package list; never register into it."""
    kinds = ArtifactRegistry()
    nunavut_packages().register(kinds)
    return kinds


@cache
def nunavut_units() -> UnitRegistry:
    """The units of the Nunavut package list; never register into it."""
    registry = UnitRegistry()
    nunavut_packages().register_units(registry)
    return registry


@cache
def nunavut_capabilities() -> CapabilityRegistry:
    """The capabilities of the Nunavut package list; never register into it."""
    registry = CapabilityRegistry()
    nunavut_packages().register_capabilities(registry)
    return registry


@cache
def nunavut_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Nunavut package list; never register into it."""
    registry = ParameterParserRegistry()
    nunavut_packages().register_parameter_parsers(registry)
    return registry


def nunavut_service(tmp_path: Path, manifest: str) -> TaxComputationService:
    """The engine over the Nunavut package list, with `manifest` as the Nunavut 2025 manifest.

    The manifest text is written to a temporary folder that stands in for the Nunavut package's
    own directory, so a test can declare imports (and their dataset swaps) without the real
    manifest; every other root, and the Nunavut datasets, are the real ones.
    """
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "manifest.yaml").write_text(manifest, encoding="utf-8")
    roots = {**nunavut_packages().roots(), Namespace("ca-nu"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nunavut_kinds(), nunavut_units()),
        YamlParameterSource(
            nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
        ),
        nunavut_capabilities(),
    )
