"""Every `ca-nu` dataset family that 2025 declares has a 2026 file, except the Schedule 6
Canada workers benefit figures, which stay 2025 until the 2026 Nunavut form is out."""

from __future__ import annotations

from pathlib import Path

from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import nunavut_packages

SCHEDULE_6_FAMILIES = {
    "cwb_base_amount",
    "cwb_maximum",
    "cwb_rate",
    "cwb_reduction_rate",
    "cwb_reduction_threshold",
}


def _parameters_dir() -> Path:
    return nunavut_packages().roots()[Namespace("ca-nu")] / "parameters"


def test_every_family_with_a_2025_file_has_a_2026_file_except_schedule_6() -> None:
    families = sorted(p for p in _parameters_dir().iterdir() if p.is_dir())

    assert families
    missing = [p.name for p in families if not (p / "2026.yaml").is_file()]
    assert missing == sorted(SCHEDULE_6_FAMILIES)
    assert all((p / "2025.yaml").is_file() for p in families)
