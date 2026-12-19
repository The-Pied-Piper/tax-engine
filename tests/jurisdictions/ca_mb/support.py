"""The Manitoba package list and the registries built over it.

Manitoba is listed in `tax_engine.registrations.JURISDICTIONS`, and a test of the registered engine
takes the `take_home_service` fixture of `conftest.py` or the registries of
`tax_engine.registrations`. The tests written before the listing build their own package list
(core, federal, Manitoba) here and take their kinds and capabilities from it. Each registry is
built once per test process; never register into one.
"""

from functools import cache
from pathlib import Path

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.domain.artifact import ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.unit import UnitRegistry

MB428_LINE_16_STUB = Path(__file__).parent / "mb428_line_16_stub.yaml"
"""A stand-in for the MB428 credits form that exports line 16, for tests of MB479 alone."""
MB428_LINES_13_AND_16_STUB = Path(__file__).parent / "mb428_lines_13_and_16_stub.yaml"
"""A stand-in for the first part of the MB428 credits form that exports lines 13 and 16, for tests
of Schedule MB428-A alone."""
MB428_S2_LINES_STUB = Path(__file__).parent / "mb428_s2_lines_stub.yaml"
"""A stand-in for Schedule MB(S2) that exports the five lines Schedule MB428-A lines 5 and 6 read,
for tests of Schedule MB428-A alone."""
MB479_COUNTS_STUB = Path(__file__).parent / "mb479_counts_stub.yaml"
"""A stand-in for MB479 that exports only the three counts of lines 14 to 16, for tests of Schedule
MB428-A alone."""


@cache
def manitoba_packages() -> JurisdictionPackages:
    """The packages a Manitoba return needs: core, federal and Manitoba."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_mb,
        )
    )


@cache
def manitoba_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Manitoba package list; never register into it."""
    kinds = ArtifactRegistry()
    manitoba_packages().register(kinds)
    return kinds


@cache
def manitoba_units() -> UnitRegistry:
    """The units of the Manitoba package list; never register into it."""
    registry = UnitRegistry()
    manitoba_packages().register_units(registry)
    return registry


@cache
def manitoba_capabilities() -> CapabilityRegistry:
    """The capabilities of the Manitoba package list; never register into it."""
    registry = CapabilityRegistry()
    manitoba_packages().register_capabilities(registry)
    return registry


@cache
def manitoba_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Manitoba package list; never register into it."""
    registry = ParameterParserRegistry()
    manitoba_packages().register_parameter_parsers(registry)
    return registry
