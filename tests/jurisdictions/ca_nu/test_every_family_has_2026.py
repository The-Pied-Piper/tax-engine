"""Every `ca-nu` dataset family that 2025 declares has a 2026 file. The Schedule 6 Canada workers
benefit figures are carried forward from 2025 as provisional until the 2026 Nunavut form is out, so
that the return summary composes for 2026 (they feed T1 line 45300, which is after line 43500 and
not in the take-home)."""

from __future__ import annotations

from pathlib import Path

from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import nunavut_packages


def _parameters_dir() -> Path:
    return nunavut_packages().roots()[Namespace("ca-nu")] / "parameters"


def test_every_family_with_a_2025_file_has_a_2026_file() -> None:
    families = sorted(p for p in _parameters_dir().iterdir() if p.is_dir())

    assert families
    missing = [p.name for p in families if not (p / "2026.yaml").is_file()]
    assert missing == []
    assert all((p / "2025.yaml").is_file() for p in families)
