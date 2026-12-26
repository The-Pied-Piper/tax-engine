"""NS428 (2025) low-income tax reduction (lines 65 to 85): the optional prison answer, as the Nova
Scotia take-home manifest part declares it.

Nova Scotia guide 5003-PC ("Nova Scotia low-income tax reduction"): "You cannot claim the tax
reduction if, on December 31, 2025, you were confined to a prison or a similar institution for a
total of more than six months during 2025." The answer is the filer's: 1 for yes, 0 or blank for
no. A request that leaves it out is read as blank, and the gate (the part's own test pins it) reads
that blank as 0 and refuses a count above 1.

The real part is loaded under a test-local header over the Nova Scotia package list of `support.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_ns
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_kinds,
    nova_scotia_packages,
    nova_scotia_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

PART = Path(tax_engine.jurisdictions.ca_ns.__file__).parent / (
    "manifests/2025/ns428_line_78_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-NS
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
PRISON = "ca-ns/ns428_confined_to_institution_line_78"
CONDITION = (
    "on December 31, 2025, you were confined to a prison or a similar institution for a total of "
    "more than six months during 2025"
)


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    form = {
        "form": {"name": "ca-ns/ns428", "required": True, "exports": [PRISON]},
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(
        nova_scotia_packages().roots(), nova_scotia_kinds(), nova_scotia_units()
    )
    return source.load(folder)


def test_the_part_declares_only_the_optional_answer_as_printed() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-ns/ns428"}
    assert part["inputs"] == [
        {
            "name": PRISON,
            "title": (
                "On December 31, you were confined to a prison or a similar institution for a "
                "total of more than six months during the year (1 for yes, 0 for no)"
            ),
            "reference": "78",
            "required": False,
            "default": None,
            "basis": f"You cannot claim the tax reduction if, {CONDITION}",
        }
    ]


def test_the_answer_is_a_registered_non_negative_count_left_blank_by_default(
    tmp_path: Path,
) -> None:
    kind = nova_scotia_kinds().kind(PRISON)
    declaration = input_named(_manifest(tmp_path), PRISON)
    default = declaration.default_artifact(kind)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
    assert not declaration.required
    assert default is not None and default.is_blank
