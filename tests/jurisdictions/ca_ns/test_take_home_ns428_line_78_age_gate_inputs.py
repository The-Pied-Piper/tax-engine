"""NS428 (2025) lines 65 to 85's optional yes or no inputs, as the Nova Scotia take-home manifest
part declares it.

Nova Scotia guide 5003-PC (Nova Scotia low-income tax reduction): "If you had a spouse or
common-law partner on December 31, 2025, you and your spouse or common-law partner need to decide
who will claim the low-income tax reduction", and "You cannot claim the tax reduction if, on
December 31, 2025, you were confined to a prison or a similar institution for a total of more than
six months during 2025". Two inputs, the filer's answers: 1 for yes, 0 or blank for no. A request
that leaves one out is read as blank, and the age-gate steps read that blank as 0 (the part's own
test pins them). Above 1 is refused there too.

The real part is loaded under a test-local header over the Nova Scotia package list of `support.py`.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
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
    "manifests/2025/ns428_line_78_age_gate_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-NS
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
IDENTIFIER = "ca-ns/ns428_spouse_claiming_reduction"
PRISON = "ca-ns/ns428_confined_to_institution_line_78"
BASIS = (
    "If you had a spouse or common-law partner on December 31, 2025, you and your spouse or "
    "common-law partner need to decide who will claim the low-income tax reduction"
)
PRISON_BASIS = (
    "You cannot claim the tax reduction if, on December 31, 2025, you were confined to a prison "
    "or a similar institution for a total of more than six months during 2025"
)


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    form = {
        "form": {"name": "ca-ns/ns428", "required": True, "exports": [IDENTIFIER, PRISON]},
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(
        nova_scotia_packages().roots(), nova_scotia_kinds(), nova_scotia_units()
    )
    return source.load(folder)


def test_the_part_declares_only_the_two_optional_answers_as_printed() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-ns/ns428"}
    assert part["inputs"] == [
        {
            "name": IDENTIFIER,
            "title": (
                "Your spouse or common-law partner is claiming the low-income tax reduction "
                "(1 for yes, 0 for no)"
            ),
            "reference": "65 to 85",
            "required": False,
            "default": None,
            "basis": BASIS,
        },
        {
            "name": PRISON,
            "title": (
                "On December 31, you were confined to a prison or a similar institution for a "
                "total of more than six months during the year (1 for yes, 0 for no)"
            ),
            "reference": "65 to 85",
            "required": False,
            "default": None,
            "basis": PRISON_BASIS,
        },
    ]


@pytest.mark.parametrize("identifier", [IDENTIFIER, PRISON])
def test_each_answer_is_a_registered_non_negative_count_left_blank_by_default(
    tmp_path: Path, identifier: str
) -> None:
    kind = nova_scotia_kinds().kind(identifier)
    declaration = input_named(_manifest(tmp_path), identifier)
    default = declaration.default_artifact(kind)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
    assert not declaration.required
    assert default is not None and default.is_blank
