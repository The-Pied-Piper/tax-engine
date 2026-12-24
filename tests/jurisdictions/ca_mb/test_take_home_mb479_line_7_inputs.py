"""MB479 (2025) line 7's five optional yes or no inputs, as the Manitoba take-home manifest part
declares them.

Manitoba guide 5007-PC (Form MB479, Personal tax credit, "Individuals who do not qualify"): "You
cannot claim this credit if any of the following applies: You were claimed as a dependant by
anyone on their Form MB428 / You were confined to a prison or a similar institution at the end of
the year and you were there for six months or more during the year / Your spouse or common-law
partner is claiming a transfer of part or all of your age amount or your disability amount on
their Schedule MB(S2) / Another person is claiming a transfer of part or all of your disability
amount on line 58480 of their Form MB428". One input for each bullet, in the guide's order, each
the filer's answer: 1 for yes, 0 or blank for no. A request that leaves one out is read as blank,
and the line 7 steps read that blank as 0 (the part's own test pins them). Above 1 is refused there
too.

The real part is loaded under a test-local header over the Manitoba package list of `support.py`.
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

PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_line_7_inputs.yaml"
)
HEADER = """\
jurisdiction: CA-MB
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
LEAD_IN = "You cannot claim this credit if any of the following applies: "
RESIDENCY = "ca-mb/mb479_not_resident_line_7"
# The residency answer is yes when the filer was not a resident; its basis is the guide sentence.
RESIDENCY_BASIS = (
    "You must have been a resident of Manitoba at the end of the year to claim this credit"
)
CLAIMING = "ca-mb/mb479_spouse_claiming_credit_line_7"
# The one-claim-per-couple answer is yes when the partner is claiming it; its basis is the guide.
CLAIMING_BASIS = (
    "You and your spouse or common-law partner need to decide who will claim this credit for "
    "both of you. Only one of you must claim this amount"
)
# (identifier, the printed bullet), in the guide's order.
BULLETS = [
    (
        "ca-mb/mb479_claimed_as_dependant_line_7",
        "You were claimed as a dependant by anyone on their Form MB428",
    ),
    (
        "ca-mb/mb479_confined_to_institution_line_7",
        "You were confined to a prison or a similar institution at the end of the year and you "
        "were there for six months or more during the year",
    ),
    (
        "ca-mb/mb479_spouse_transfer_line_7",
        "Your spouse or common-law partner is claiming a transfer of part or all of your age "
        "amount or your disability amount on their Schedule MB(S2)",
    ),
    (
        "ca-mb/mb479_disability_transfer_line_7",
        "Another person is claiming a transfer of part or all of your disability amount on line "
        "58480 of their Form MB428",
    ),
    (
        "ca-mb/mb479_not_resident_line_7",
        "You were not a resident of Manitoba at the end of the year",
    ),
    (
        "ca-mb/mb479_spouse_claiming_credit_line_7",
        "Your spouse or common-law partner is claiming this credit for both of you",
    ),
]


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    form = {
        "form": {
            "name": "ca-mb/mb479",
            "required": True,
            "exports": [identifier for identifier, _ in BULLETS],
        },
        "capabilities": [],
    }
    (folder / "form.yaml").write_text(yaml.safe_dump(form), encoding="utf-8")
    source = YamlJurisdictionSource(manitoba_packages().roots(), manitoba_kinds(), manitoba_units())
    return source.load(folder)


def test_the_part_declares_only_the_six_optional_answers_as_printed() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["inputs"] == [
        {
            "name": identifier,
            "title": f"{bullet} (1 for yes, 0 for no)",
            "reference": "7",
            "required": False,
            "default": None,
            "basis": {RESIDENCY: RESIDENCY_BASIS, CLAIMING: CLAIMING_BASIS}.get(
                identifier, LEAD_IN + bullet
            ),
        }
        for identifier, bullet in BULLETS
    ]


@pytest.mark.parametrize(("identifier", "bullet"), BULLETS)
def test_each_answer_is_a_registered_non_negative_count_left_blank_by_default(
    tmp_path: Path, identifier: str, bullet: str
) -> None:
    kind = manitoba_kinds().kind(identifier)
    declaration = input_named(_manifest(tmp_path), identifier)
    default = declaration.default_artifact(kind)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
    assert not declaration.required
    assert default is not None and default.is_blank
