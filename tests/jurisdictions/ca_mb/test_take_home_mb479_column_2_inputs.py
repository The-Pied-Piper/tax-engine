"""MB479 (2025) column 2's two optional yes or no inputs, as the Manitoba take-home manifest part
declares them.

Manitoba guide 5007-PC, partner died in the year: "do not complete lines 1 to 5 in column 2". Form
MB479 line 60890 says the same for separate principal residences for medical reasons. Each input is
the filer's answer: 1 for yes, 0 or blank for no. The kinds and the zeroing of column 2 are pinned
by `test_take_home_mb479_column_2_values.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_mb.support import (
    manitoba_kinds,
    manitoba_packages,
    manitoba_units,
)
from tests.manifest_support import input_named

PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_column_2_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-MB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
DIED = "ca-mb/mb479_spouse_died_column_2"
MEDICAL = "ca-mb/mb479_separate_residences_medical_line_60890"


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    form = {
        "form": {"name": "ca-mb/mb479", "required": True, "exports": [DIED, MEDICAL]},
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(manitoba_packages().roots(), manitoba_kinds(), manitoba_units())
    return source.load(folder)


def test_the_part_declares_only_the_two_optional_answers_as_printed() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["inputs"] == [
        {
            "name": DIED,
            "title": "Your spouse or common-law partner died in the year (1 for yes, 0 for no)",
            "reference": "5 (column 2)",
            "required": False,
            "default": None,
            "basis": "When you calculate your family income (lines 1 to 6 of Form MB479), do not "
            "complete lines 1 to 5 in column 2",
        },
        {
            "name": MEDICAL,
            "title": "You and your spouse or common-law partner occupied separate principal "
            "residences for medical reasons at the end of the year (1 for yes, 0 for no)",
            "reference": "60890",
            "required": False,
            "default": None,
            "basis": "If you and your spouse or common-law partner occupied separate principal "
            "residences for medical reasons at the end of the year, do not complete lines 1 to 5 "
            "of column 2",
        },
    ]


@pytest.mark.parametrize("identifier", [DIED, MEDICAL])
def test_the_answer_is_left_blank_by_default(tmp_path: Path, identifier: str) -> None:
    declaration = input_named(_manifest(tmp_path), identifier)
    default = declaration.default_artifact(manitoba_kinds().kind(identifier))

    assert not declaration.required
    assert default is not None and default.is_blank
