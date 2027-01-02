"""NT479 (2025) line 18's input, as the Northwest Territories take-home manifest part declares it.

Form text (Form NT479, CRA 5012-TC): "Line 18 and line 62480: If you had a spouse or common-law
partner on December 31, 2025, enter the basic credit for self from their Form NT479. If not, enter
"0"." The input is the spouse's NT479 line 13 in dollars, an optional amount, not a printed line;
a request that leaves it out is read as blank, and line 18 then takes the figure worked out from
the partner's net income (test_take_home_nt479_line_18.py).

The real part is loaded under a test-local header and form, as the take-home header is another
part's.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.manifest import Manifest
from tests.jurisdictions.ca_nt.credits_support import HEADER
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

IDENTIFIER = "ca-nt/nt479_spouse_basic_credit_entered"
PART = (
    Path(tax_engine.jurisdictions.ca_nt.__file__).parent
    / "manifests"
    / "2025"
    / "nt479_line_18_input.yaml"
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
    assert "from their Form NT479" in declaration.basis
    assert declaration.reference is None
    assert declaration.unit == "ca/cad"


def test_a_request_that_leaves_the_line_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), IDENTIFIER)
    default = declaration.default_artifact(northwest_territories_kinds().kind(IDENTIFIER))

    assert default is not None and default.is_blank


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = northwest_territories_kinds().kind(IDENTIFIER)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
