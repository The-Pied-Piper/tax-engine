"""YT428 (2025) line 33's input, as the Yukon take-home manifest part declares it.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 33 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule YT(S2))". A salary-only caller has none, so a
request that leaves the line out is read as blank. The real part is loaded under a test-local
header and form, as the take-home header is another part.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_yt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33,
)
from tests.jurisdictions.ca_yt.credits_support import HEADER
from tests.jurisdictions.ca_yt.support import (
    yukon_kinds,
    yukon_packages,
    yukon_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-yt/yt428_amounts_transferred_from_spouse_or_partner_line_33"
PRINTED_BASIS = (
    "Line 33 and line 58640: Amounts transferred from your spouse or "
    "common-law partner (attach Schedule YT(S2))"
)
PART = (
    Path(tax_engine.jurisdictions.ca_yt.__file__).parent
    / "manifests"
    / "2025"
    / "yt428_credits_line_33_input.yaml"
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
    assert (
        declaration.title
        == "Amounts transferred from your spouse or common-law partner (attach Schedule YT(S2))"
    )
    assert declaration.reference == "33"
    assert declaration.unit == "ca/cad"


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(yukon_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
