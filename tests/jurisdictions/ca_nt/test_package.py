"""The Northwest Territories package: its namespace, its capabilities subpackage, its catalog
and its place in its own package list. Importing it registers nothing in the bundled list."""

from __future__ import annotations

import sys
from pathlib import Path

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_capabilities,
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)


def test_declares_its_namespace() -> None:
    assert tax_engine.jurisdictions.ca_nt.NAMESPACE == "ca-nt"


def test_importing_the_package_imports_its_capabilities() -> None:
    capabilities = sys.modules["tax_engine.jurisdictions.ca_nt.capabilities"]

    assert tax_engine.jurisdictions.ca_nt.capabilities is capabilities
    assert capabilities.NAMESPACE == "ca-nt"


def test_the_catalog_is_in_the_northwest_territories_namespace() -> None:
    from tax_engine.jurisdictions.ca_nt.catalog import CATALOG

    assert CATALOG.namespace == Namespace("ca-nt")


def test_the_northwest_territories_package_list_registers_without_a_clash() -> None:
    assert northwest_territories_kinds().identifiers()
    assert northwest_territories_capabilities() is not None


def test_the_roots_map_the_northwest_territories_namespace_to_its_directory() -> None:
    directory = Path(tax_engine.jurisdictions.ca_nt.__file__).parent

    assert northwest_territories_packages().roots()[Namespace("ca-nt")] == directory


def test_importing_the_package_imports_its_trace_and_trace_english_packages() -> None:
    trace = sys.modules["tax_engine.jurisdictions.ca_nt.trace"]
    trace_english = sys.modules["tax_engine.jurisdictions.ca_nt.trace_english"]

    assert tax_engine.jurisdictions.ca_nt.trace is trace
    assert tax_engine.jurisdictions.ca_nt.trace_english is trace_english
    assert {"trace", "trace_english"} <= set(tax_engine.jurisdictions.ca_nt.__all__)


def test_importing_the_package_registers_nothing_in_the_bundled_package_list() -> None:
    from tax_engine.registrations import CORE_PACKAGES

    assert tax_engine.jurisdictions.ca_nt not in CORE_PACKAGES


def test_the_2025_manifest_loads() -> None:
    source = YamlJurisdictionSource(
        northwest_territories_packages().roots(),
        northwest_territories_kinds(),
        northwest_territories_units(),
    )

    (manifest,) = source.get_jurisdiction(JurisdictionCode("CA-NT")).manifests

    assert manifest.valid_from_tax_year == 2025


def test_northwest_territories_is_not_yet_listed_in_the_registered_jurisdictions() -> None:
    from tax_engine.registrations import JURISDICTIONS

    assert Namespace("ca-nt") not in JURISDICTIONS.roots()
