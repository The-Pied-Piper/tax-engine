"""NT428 (2025) line 43's input, as the Northwest Territories take-home manifest part declares it.

Form text (Form NT428, CRA 5012-c-25e.txt): "Line 43 and line 58729: Allowable amount of medical
expenses for other dependants (use Worksheet NT428)". A salary-only caller has none, so a request
that leaves the line out is read as blank. The real part is loaded under a test-local header and
form, as the take-home header is another part.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_nt.catalog import NT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_43
from tests.jurisdictions.ca_nt.credits_support import HEADER
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-nt/nt428_other_dependants_medical_expenses_line_43"
PRINTED_BASIS = (
    "Line 43 and line 58729: Allowable amount of medical expenses for other dependants "
    "(use Worksheet NT428)"
)
PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt428_credits_line_43_input.yaml"
)
FORM = """\
form:
  name: ca-nt/nt428_credits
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
    assert declaration.basis == PRINTED_BASIS
    assert (
        declaration.title
        == "Allowable amount of medical expenses for other dependants (use Worksheet NT428)"
    )
    assert declaration.reference == "43"
    assert declaration.unit == "ca/cad"
    assert declaration.whole_cents


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(northwest_territories_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert kind is NT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_43
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
