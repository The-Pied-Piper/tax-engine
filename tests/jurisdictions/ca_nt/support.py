"""The Northwest Territories package list and the registries built over it.

The Northwest Territories line tests build their own package list (core, federal, Northwest
Territories) here and take their kinds and capabilities from it; the full return is tested over
the registered list (`tax_engine.registrations.JURISDICTIONS`). Each registry is built once per
test process; never register into one.
"""

from functools import cache

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nt
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.unit import UnitRegistry


@cache
def northwest_territories_packages() -> JurisdictionPackages:
    """The packages a Northwest Territories return needs: core, federal, Northwest Territories."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_nt,
        )
    )


@cache
def northwest_territories_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Northwest Territories package list; never register into it."""
    kinds = ArtifactRegistry()
    northwest_territories_packages().register(kinds)
    return kinds


@cache
def northwest_territories_units() -> UnitRegistry:
    """The units of the Northwest Territories package list; never register into it."""
    registry = UnitRegistry()
    northwest_territories_packages().register_units(registry)
    return registry


@cache
def northwest_territories_capabilities() -> CapabilityRegistry:
    """The capabilities of the Northwest Territories package list; never register into it."""
    registry = CapabilityRegistry()
    northwest_territories_packages().register_capabilities(registry)
    return registry


@cache
def northwest_territories_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Northwest Territories package list; never register into it."""
    registry = ParameterParserRegistry()
    northwest_territories_packages().register_parameter_parsers(registry)
    return registry
