"""The Nunavut package list and the registries built over it.

Nunavut's tests build their own package list (core, federal, Nunavut) here and take their kinds
and capabilities from it; Nunavut is not yet listed in
`tax_engine.registrations.JURISDICTIONS`. Each registry is built once per test process; never
register into one.
"""

from functools import cache

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nu
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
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
