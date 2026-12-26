"""The Saskatchewan package list and the registries built over it.

Saskatchewan is listed in `tax_engine.registrations.JURISDICTIONS`, and a test of the registered
engine takes the `take_home_service` fixture of `conftest.py` or the registries of
`tax_engine.registrations`. The tests written before the listing build their own package list
(core, federal, Saskatchewan) here and take their kinds and capabilities from it. Each registry is
built once per test process; never register into one.
"""

from functools import cache

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_sk
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.unit import UnitRegistry


@cache
def saskatchewan_packages() -> JurisdictionPackages:
    """The packages a Saskatchewan return needs: core, federal and Saskatchewan."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_sk,
        )
    )


@cache
def saskatchewan_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Saskatchewan package list; never register into it."""
    kinds = ArtifactRegistry()
    saskatchewan_packages().register(kinds)
    return kinds


@cache
def saskatchewan_units() -> UnitRegistry:
    """The units of the Saskatchewan package list; never register into it."""
    registry = UnitRegistry()
    saskatchewan_packages().register_units(registry)
    return registry


@cache
def saskatchewan_capabilities() -> CapabilityRegistry:
    """The capabilities of the Saskatchewan package list; never register into it."""
    registry = CapabilityRegistry()
    saskatchewan_packages().register_capabilities(registry)
    return registry


@cache
def saskatchewan_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Saskatchewan package list; never register into it."""
    registry = ParameterParserRegistry()
    saskatchewan_packages().register_parameter_parsers(registry)
    return registry


# Schedule SK(S2), test-local, for a test that composes line 41 of the credits form without the
# schedule: it takes line 13, which line 41 reads across the forms, as an input of 0.
SK428_S2_FORM = (
    "form:\n  name: ca-sk/sk428_s2\n  required: true\n  exports:\n"
    "    - ca-sk/sk428_s2_amounts_transferred_line_13\n"
    "inputs:\n"
    "  - name: ca-sk/sk428_s2_amounts_transferred_line_13\n"
    '    title: "Provincial amounts transferred from your spouse or common-law partner"\n'
    '    reference: "13"\n'
    "    unit: ca/cad\n"
    "    required: false\n"
    '    default: "0"\n'
    '    basis: "Line 13"\n'
)
