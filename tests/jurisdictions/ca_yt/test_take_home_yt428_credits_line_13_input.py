"""YT428 (2025) line 13's input, as the Yukon take-home manifest part declares it.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 13 and line 58170: Caregiver amount for spouse
or common-law partner, or eligible dependant age 18 or older (amount from line 30425 of your
return)". A salary-only caller has none, so a request that leaves the line out is read as blank.
The real part is loaded under a test-local header and form."""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_yt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_CAREGIVER_SPOUSE_OR_ELIGIBLE_DEPENDANT_AMOUNT_LINE_13,
)
from tests.jurisdictions.ca_yt.credits_support import HEADER
from tests.jurisdictions.ca_yt.support import (
    yukon_kinds,
    yukon_packages,
    yukon_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-yt/yt428_caregiver_spouse_or_eligible_dependant_amount_line_13"
PRINTED_BASIS = (
    "Line 13 and line 58170: Caregiver amount for spouse or common-law partner, or eligible "
    "dependant age 18 or older (amount from line 30425 of your return)"
)
PART = (
    Path(tax_engine.jurisdictions.ca_yt.__file__).parent
    / "manifests"
    / "2025"
    / "yt428_credits_line_13_input.yaml"
)
FORM = """\
form:
  name: ca-yt/yt428_credits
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
        yukon_packages().roots(),
        yukon_kinds(),
        yukon_units(),
    )
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [IDENTIFIER]
    declaration = input_named(manifest, IDENTIFIER)
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert declaration.title == (
        "Caregiver amount for spouse or common-law partner, or eligible dependant age 18 "
        "or older (amount from line 30425 of your return)"
    )
    assert declaration.reference == "13"
    assert declaration.unit == "ca/cad"


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(yukon_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_CAREGIVER_SPOUSE_OR_ELIGIBLE_DEPENDANT_AMOUNT_LINE_13
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
