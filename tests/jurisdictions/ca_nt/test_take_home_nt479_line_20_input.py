"""NT479 (2025) line 20's input, as the Northwest Territories take-home manifest part declares it.

Form text (Form NT479, CRA 5012-TC): "If you had a spouse or common-law partner on December 31,
2025, only one of you can claim the cost of living tax credit supplement for your family. If your
spouse or common-law partner claimed the supplement for your family, enter "0" on line 20 and
continue on line 21." The input is the filer's answer, a yes/no count (1 the spouse or common-law
partner claimed it, 0 or blank not). A request that leaves it out is read as blank and the line 20
step reads that blank as 0.

The real part is loaded under a test-local header and form, as the take-home header is another
part's."""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_nt.credits_support import HEADER
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-nt/nt479_spouse_claimed_supplement"
PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt479_line_20_input.yaml"
)
FORM = """\
form:
  name: ca-nt/nt479
  required: true
  exports:
    - ca/total_income
capabilities: []
"""


def _manifest(tmp_path: Path) -> Manifest:
    folder = tmp_path / "manifest"
    folder.mkdir()
    (folder / "header.yaml").write_text(HEADER)
    shutil.copy(PART, folder / PART.name)
    (folder / "form.yaml").write_text(FORM)
    source = YamlJurisdictionSource(
        northwest_territories_packages().roots(),
        northwest_territories_kinds(),
        northwest_territories_units(),
    )
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [IDENTIFIER]
    declaration = input_named(manifest, IDENTIFIER)
    assert not declaration.required
    assert declaration.basis is not None
    assert (
        "If your spouse or common-law partner claimed the supplement for your family"
        in declaration.basis
    )
    assert declaration.reference == "20"


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(northwest_territories_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_count_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert isinstance(kind, CountKind)
    assert non_negative(kind)
