"""The New Brunswick package list and the registries built over it.

New Brunswick is listed in `tax_engine.registrations.JURISDICTIONS`, and a test of the registered
engine takes the registries of `tax_engine.registrations`. The tests written before the listing
build their own package list (core, federal, New Brunswick) here and take their kinds and
capabilities from it. Each registry is built once per test process; never register into one.
"""

from functools import cache

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nb
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.unit import UnitRegistry


@cache
def new_brunswick_packages() -> JurisdictionPackages:
    """The packages a New Brunswick return needs: core, federal and New Brunswick."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_nb,
        )
    )


@cache
def new_brunswick_kinds() -> ArtifactRegistry:
    """The artifact kinds of the New Brunswick package list; never register into it."""
    kinds = ArtifactRegistry()
    new_brunswick_packages().register(kinds)
    return kinds


@cache
def new_brunswick_units() -> UnitRegistry:
    """The units of the New Brunswick package list; never register into it."""
    registry = UnitRegistry()
    new_brunswick_packages().register_units(registry)
    return registry


@cache
def new_brunswick_capabilities() -> CapabilityRegistry:
    """The capabilities of the New Brunswick package list; never register into it."""
    registry = CapabilityRegistry()
    new_brunswick_packages().register_capabilities(registry)
    return registry


@cache
def new_brunswick_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the New Brunswick package list; never register into it."""
    registry = ParameterParserRegistry()
    new_brunswick_packages().register_parameter_parsers(registry)
    return registry


# Schedule NB(S2), test-local, for a test that composes line 37 of the credits form without the
# schedule: it takes line 12, which line 37 reads across the forms, as an input of 0.
NB428_S2_FORM = (
    "form:\n  name: ca-nb/nb428_s2\n  required: true\n  exports:\n"
    "    - ca-nb/nb428_s2_amounts_transferred_line_12\n"
    "inputs:\n"
    "  - name: ca-nb/nb428_s2_amounts_transferred_line_12\n"
    '    title: "Provincial amounts transferred from your spouse or common-law partner"\n'
    '    reference: "12"\n'
    "    unit: ca/cad\n"
    "    required: false\n"
    '    default: "0"\n'
    '    basis: "Line 12"\n'
)

TRANSFERRED_LINE_12 = "ca-nb/nb428_s2_amounts_transferred_line_12"
