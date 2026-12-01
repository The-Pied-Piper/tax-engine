"""The Nunavut package scaffold: importing it, loading its manifest, and that it is not yet
listed in `JURISDICTIONS`."""

from __future__ import annotations

from pathlib import Path

import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.registrations import JURISDICTIONS
from tests.jurisdictions.ca_nu.support import nunavut_kinds, nunavut_packages, nunavut_units


def test_the_package_directory_is_the_root_of_the_nunavut_namespace() -> None:
    assert tax_engine.jurisdictions.ca_nu.NAMESPACE == "ca-nu"
    assert (
        nunavut_packages().roots()[Namespace("ca-nu")]
        == Path(tax_engine.jurisdictions.ca_nu.__file__).parent
    )


def test_the_2025_manifest_loads() -> None:
    source = YamlJurisdictionSource(nunavut_packages().roots(), nunavut_kinds(), nunavut_units())

    (manifest,) = source.get_jurisdiction(JurisdictionCode("CA-NU")).manifests

    assert manifest.valid_from_tax_year == 2025


def test_nunavut_is_not_yet_listed_in_the_registered_jurisdictions() -> None:
    assert Namespace("ca-nu") not in JURISDICTIONS.roots()
