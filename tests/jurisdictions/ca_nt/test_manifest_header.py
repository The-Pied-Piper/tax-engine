"""The header of the Northwest Territories 2025 manifest: the return's identity, its outputs and its
federal imports. It declares no inputs yet and swaps no dataset on the federal Schedule 6, because
the general Schedule 6 applies to Northwest Territories."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)

MANIFEST = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025" / "manifest.yaml"
)


def _header() -> dict[str, Any]:
    header = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(header, dict)
    return header


def test_the_return_identity() -> None:
    header = _header()

    assert header["jurisdiction"] == "CA-NT"
    assert header["version"] == 1
    assert header["valid_from_tax_year"] == 2025
    assert header["title"] == "Return summary"


def test_the_return_exports_the_refund_and_the_average_and_marginal_rates_and_no_capabilities() -> (
    None
):
    header = _header()

    assert header["outputs"] == [
        "ca/refund_or_balance_owing",
        "ca-nt/average_tax_rate",
        "ca-nt/marginal_tax_rate",
    ]
    assert header["capabilities"] == []


def test_the_federal_forms_are_imported_in_order() -> None:
    assert _header()["imports"] == [
        "ca/t1_employment_income",
        "ca/t1_taxable_income",
        "ca/t2222",
        "ca/t1_deductions_from_net_income",
        "ca/t1_lines_copied_by_provinces",
        "ca/t1_personal_amounts_copied_by_provinces",
        "ca/schedule_2",
        "ca/schedule_5",
        "ca/schedule_6",
        "ca/schedule_7",
        "ca/schedule_15",
        "ca/schedule_8",
        "ca/schedule_9",
        "ca/schedule_9_allowable_donations",
        "ca/t2204",
        "ca/federal_worksheet_line_45200",
        "ca/t1_tax_and_credits",
        "ca/t1_refund_or_balance_owing",
        "ca/take_home_average_rate",
        "ca/t691",
        "ca/take_home_marginal_rates",
        "ca/take_home_marginal_rates_northern_residents",
    ]


def test_schedule_6_is_imported_without_a_dataset_swap() -> None:
    imports = _header()["imports"]

    assert all(isinstance(entry, str) for entry in imports)


def test_the_header_declares_no_inputs() -> None:
    assert "inputs" not in _header()


def test_the_manifest_loads_with_the_federal_imports() -> None:
    source = YamlJurisdictionSource(
        northwest_territories_packages().roots(),
        northwest_territories_kinds(),
        northwest_territories_units(),
    )

    manifest = source.load(MANIFEST.parent)

    assert manifest.jurisdiction.value == "CA-NT"
    assert manifest.valid_from_tax_year == 2025
