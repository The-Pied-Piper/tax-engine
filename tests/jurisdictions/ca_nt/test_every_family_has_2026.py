"""Every `ca-nt` dataset family that 2025 declares has a 2026 file."""

from __future__ import annotations

from pathlib import Path

from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nt.support import northwest_territories_packages


def _parameters_dir() -> Path:
    return northwest_territories_packages().roots()[Namespace("ca-nt")] / "parameters"


def test_every_family_with_a_2025_file_has_a_2026_file() -> None:
    families = sorted(p for p in _parameters_dir().iterdir() if p.is_dir())

    assert families
    assert [p.name for p in families if not (p / "2026.yaml").is_file()] == []
    assert all((p / "2025.yaml").is_file() for p in families)
