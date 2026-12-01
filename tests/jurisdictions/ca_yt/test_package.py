"""The Yukon package: its namespace, its capabilities subpackage, its catalog and its place
in the Yukon package list. Importing it registers nothing in the bundled package list."""

from __future__ import annotations

import sys
from pathlib import Path

import tax_engine.jurisdictions.ca_yt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_yt.support import (
    yukon_capabilities,
    yukon_kinds,
    yukon_packages,
    yukon_units,
)


def test_declares_its_namespace() -> None:
    assert tax_engine.jurisdictions.ca_yt.NAMESPACE == "ca-yt"


def test_importing_the_package_imports_its_capabilities() -> None:
    capabilities = sys.modules["tax_engine.jurisdictions.ca_yt.capabilities"]

    assert tax_engine.jurisdictions.ca_yt.capabilities is capabilities
    assert capabilities.NAMESPACE == "ca-yt"


def test_the_catalog_is_in_the_yukon_namespace() -> None:
    from tax_engine.jurisdictions.ca_yt.catalog import CATALOG

    assert CATALOG.namespace == Namespace("ca-yt")


def test_the_yukon_package_list_registers_without_a_clash() -> None:
    assert yukon_kinds().identifiers()
    assert yukon_capabilities() is not None


def test_the_roots_map_the_yukon_namespace_to_its_directory() -> None:
    directory = Path(tax_engine.jurisdictions.ca_yt.__file__).parent

    assert yukon_packages().roots()[Namespace("ca-yt")] == directory


def test_importing_the_package_imports_its_trace_and_trace_english_packages() -> None:
    trace = sys.modules["tax_engine.jurisdictions.ca_yt.trace"]
    trace_english = sys.modules["tax_engine.jurisdictions.ca_yt.trace_english"]

    assert tax_engine.jurisdictions.ca_yt.trace is trace
    assert tax_engine.jurisdictions.ca_yt.trace_english is trace_english
    assert {"trace", "trace_english"} <= set(tax_engine.jurisdictions.ca_yt.__all__)


def test_importing_the_package_registers_nothing_in_the_bundled_package_list() -> None:
    from tax_engine.registrations import CORE_PACKAGES

    assert tax_engine.jurisdictions.ca_yt not in CORE_PACKAGES


def test_the_2025_manifest_loads() -> None:
    source = YamlJurisdictionSource(yukon_packages().roots(), yukon_kinds(), yukon_units())

    (manifest,) = source.get_jurisdiction(JurisdictionCode("CA-YT")).manifests

    assert manifest.valid_from_tax_year == 2025


def test_yukon_is_not_yet_listed_in_the_registered_jurisdictions() -> None:
    from tax_engine.registrations import JURISDICTIONS

    assert Namespace("ca-yt") not in JURISDICTIONS.roots()
