"""The header of the Nunavut 2025 manifest: the return's identity and its federal imports
(Schedule 6 reads the Nunavut figures of 5014-S6)."""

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


def test_the_schedule_6_import_reads_the_nunavut_datasets() -> None:
    assert {
        "form": "ca/schedule_6",
        "datasets": {
            "ca/cwb_base_amount": "ca-nu/cwb_base_amount",
            "ca/cwb_rate": "ca-nu/cwb_rate",
            "ca/cwb_maximum": "ca-nu/cwb_maximum",
            "ca/cwb_reduction_threshold": "ca-nu/cwb_reduction_threshold",
            "ca/cwb_reduction_rate": "ca-nu/cwb_reduction_rate",
        },
    } in _header()["imports"]
