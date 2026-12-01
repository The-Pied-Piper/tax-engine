"""The header of the Nunavut 2025 manifest: the return's identity and its federal imports
(Schedule 6 reads the Nunavut figures of 5014-S6). It declares no inputs; the return summary
ticket adds its outputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu

MANIFEST = (
    Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025" / "manifest.yaml"
)


def _header() -> dict[str, Any]:
    header = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(header, dict)
    return header


def test_the_return_identity() -> None:
    header = _header()

    assert header["jurisdiction"] == "CA-NU"
    assert header["version"] == 1
    assert header["valid_from_tax_year"] == 2025
    assert header["title"] == "Return summary"


def test_the_return_declares_no_outputs_and_no_capabilities_yet() -> None:
    header = _header()

    assert header["outputs"] == []
    assert header["capabilities"] == []


def test_the_federal_forms_are_imported_in_order_and_schedule_6_reads_the_nunavut_datasets() -> (
    None
):
    assert _header()["imports"] == [
        "ca/t1_employment_income",
        "ca/t1_taxable_income",
        "ca/t1_deductions_from_net_income",
        "ca/t1_lines_copied_by_provinces",
        "ca/t1_personal_amounts_copied_by_provinces",
        {
            "form": "ca/schedule_6",
            "datasets": {
                "ca/cwb_base_amount": "ca-nu/cwb_base_amount",
                "ca/cwb_rate": "ca-nu/cwb_rate",
                "ca/cwb_maximum": "ca-nu/cwb_maximum",
                "ca/cwb_reduction_threshold": "ca-nu/cwb_reduction_threshold",
                "ca/cwb_reduction_rate": "ca-nu/cwb_reduction_rate",
            },
        },
        "ca/schedule_8",
        "ca/schedule_9",
        "ca/t2204",
        "ca/t691",
    ]


def test_the_header_declares_no_inputs() -> None:
    assert "inputs" not in _header()


def test_every_manifest_part_file_loads() -> None:
    parts = sorted(MANIFEST.parent.glob("*.yaml"))

    assert MANIFEST in parts
    for part in parts:
        assert isinstance(yaml.safe_load(part.read_text(encoding="utf-8")), dict)
