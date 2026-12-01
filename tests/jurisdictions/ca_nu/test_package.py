"""The Nunavut package: its namespace, its capabilities subpackage, its catalog and its place
in the Nunavut package list. Importing it registers nothing in the bundled package list."""

from __future__ import annotations

import sys
from pathlib import Path

import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import (
    nunavut_capabilities,
    nunavut_kinds,
    nunavut_packages,
    nunavut_units,
)


def test_declares_its_namespace() -> None:
    assert tax_engine.jurisdictions.ca_nu.NAMESPACE == "ca-nu"


def test_importing_the_package_imports_its_capabilities() -> None:
    capabilities = sys.modules["tax_engine.jurisdictions.ca_nu.capabilities"]

    assert tax_engine.jurisdictions.ca_nu.capabilities is capabilities
    assert capabilities.NAMESPACE == "ca-nu"


def test_the_catalog_is_in_the_nunavut_namespace() -> None:
    from tax_engine.jurisdictions.ca_nu.catalog import CATALOG

    assert CATALOG.namespace == Namespace("ca-nu")


def test_the_nunavut_package_list_registers_without_a_clash() -> None:
    assert nunavut_kinds().identifiers()
    assert nunavut_capabilities() is not None


def test_the_roots_map_the_nunavut_namespace_to_its_directory() -> None:
    directory = Path(tax_engine.jurisdictions.ca_nu.__file__).parent

    assert nunavut_packages().roots()[Namespace("ca-nu")] == directory


def test_importing_the_package_imports_its_trace_and_trace_english_packages() -> None:
    trace = sys.modules["tax_engine.jurisdictions.ca_nu.trace"]
    trace_english = sys.modules["tax_engine.jurisdictions.ca_nu.trace_english"]

    assert tax_engine.jurisdictions.ca_nu.trace is trace
    assert tax_engine.jurisdictions.ca_nu.trace_english is trace_english
    assert {"trace", "trace_english"} <= set(tax_engine.jurisdictions.ca_nu.__all__)


def test_importing_the_package_registers_nothing_in_the_bundled_package_list() -> None:
    from tax_engine.registrations import CORE_PACKAGES

    assert tax_engine.jurisdictions.ca_nu not in CORE_PACKAGES


def test_the_2025_manifest_loads() -> None:
    source = YamlJurisdictionSource(nunavut_packages().roots(), nunavut_kinds(), nunavut_units())

    (manifest,) = source.get_jurisdiction(JurisdictionCode("CA-NU")).manifests

    assert manifest.valid_from_tax_year == 2025


def test_nunavut_is_not_yet_listed_in_the_registered_jurisdictions() -> None:
    from tax_engine.registrations import JURISDICTIONS

    assert Namespace("ca-nu") not in JURISDICTIONS.roots()
