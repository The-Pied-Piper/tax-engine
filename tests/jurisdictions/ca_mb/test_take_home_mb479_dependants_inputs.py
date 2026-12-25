"""MB479 (2025) lines 13 to 16's eight optional answers about dependants, as the Manitoba take-home
manifest parts declare them.

Manitoba guide 5007-PC (Form MB479, Personal tax credit, "You had dependants in 2025"): "You cannot
claim the personal tax credit for a dependant who: received social assistance payments in 2025
(other than your spouse or common-law partner) / was confined to a prison or a similar institution
at the end of the year for six months or more during the year". Two inputs for each of lines 13 to
16, one for each bullet in the guide's order. Each is optional and read as blank when left out; the
line steps read that blank as 0 (the compute tests of each line pin them).

Each real part is loaded under a test-local header over the Manitoba package list of `support.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_mb.support import (
    manitoba_kinds,
    manitoba_packages,
    manitoba_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named

PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests/2025"
HEADER = """\
jurisdiction: CA-MB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
LEAD_IN = "You cannot claim the personal tax credit for a dependant who: "
SOCIAL_ASSISTANCE = (
    "received social assistance payments in 2025 (other than your spouse or common-law partner)"
)
CONFINED = (
    "was confined to a prison or a similar institution at the end of the year for six months or "
    "more during the year"
)
# (line, the stem of the two identifiers), in the form's order.
LINES = [
    ("13", "dependant"),
    ("14", "disability_claims"),
    ("15", "disabled_dependants"),
    ("16", "dependent_children"),
]


def _identifiers(line: str, stem: str) -> tuple[str, str]:
    return (
        f"ca-mb/mb479_{stem}_social_assistance_line_{line}",
        f"ca-mb/mb479_{stem}_confined_line_{line}",
    )


def _manifest(tmp_path: Path, line: str, stem: str) -> Manifest:
    part = PARTS / f"mb479_line_{line}_dependants_inputs.yaml"
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(part, folder / part.name)
    form = {
        "form": {
            "name": "ca-mb/mb479",
            "required": True,
            "exports": list(_identifiers(line, stem)),
        },
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(manitoba_packages().roots(), manitoba_kinds(), manitoba_units())
    return source.load(folder)


@pytest.mark.parametrize(("line", "stem"), LINES)
def test_each_part_declares_only_the_two_answers_as_printed(line: str, stem: str) -> None:
    part: dict[str, Any] = yaml.safe_load(
        (PARTS / f"mb479_line_{line}_dependants_inputs.yaml").read_text(encoding="utf-8")
    )

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    social_assistance, confined = part["inputs"]
    assert [i["name"] for i in part["inputs"]] == list(_identifiers(line, stem))
    assert social_assistance["basis"] == LEAD_IN + SOCIAL_ASSISTANCE
    assert confined["basis"] == LEAD_IN + CONFINED
    for declared in part["inputs"]:
        assert "reference" not in declared  # the form prints no box for the answer
        assert declared["required"] is False
        assert declared["default"] is None


@pytest.mark.parametrize(("line", "stem"), LINES)
def test_each_answer_is_a_registered_non_negative_count_left_blank_by_default(
    tmp_path: Path, line: str, stem: str
) -> None:
    manifest = _manifest(tmp_path, line, stem)

    for identifier in _identifiers(line, stem):
        kind = manitoba_kinds().kind(identifier)
        declaration = input_named(manifest, identifier)
        default = declaration.default_artifact(kind)

        assert isinstance(kind, CountKind)
        assert non_negative(kind)
        assert not declaration.required
        assert default is not None and default.is_blank
