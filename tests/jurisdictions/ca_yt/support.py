"""The Yukon package list and the registries built over it.

The Yukon line tests build their own package list (core, federal, Yukon) here and take their
kinds and capabilities from it; the full return is tested over the registered list
(`tax_engine.registrations.JURISDICTIONS`). Each registry is built once per test process; never
register into one.
"""

from functools import cache

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_yt
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.unit import UnitRegistry


@cache
def yukon_packages() -> JurisdictionPackages:
    """The packages a Yukon return needs: core, federal and Yukon."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_yt,
        )
    )


@cache
def yukon_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Yukon package list; never register into it."""
    kinds = ArtifactRegistry()
    yukon_packages().register(kinds)
    return kinds


@cache
def yukon_units() -> UnitRegistry:
    """The units of the Yukon package list; never register into it."""
    registry = UnitRegistry()
    yukon_packages().register_units(registry)
    return registry


@cache
def yukon_capabilities() -> CapabilityRegistry:
    """The capabilities of the Yukon package list; never register into it."""
    registry = CapabilityRegistry()
    yukon_packages().register_capabilities(registry)
    return registry


@cache
def yukon_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Yukon package list; never register into it."""
    registry = ParameterParserRegistry()
    yukon_packages().register_parameter_parsers(registry)
    return registry
