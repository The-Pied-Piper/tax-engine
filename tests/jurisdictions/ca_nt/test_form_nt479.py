"""The NT479 form declaration, loaded from the real part file beside a test header.

Form text (Form NT479, CRA 5012-TC, "Northwest Territories Credit"): "Line 21 and line 62510: Line
13 plus line 20 Enter this amount on line 47900 of your return." The form exports line 21, the
Northwest Territories credit, and supplies it as `ca/provincial_credits.amount`, the name the
federal T1 reads for line 47900. Line 21 is declared as an input of the test header: this test
loads only the form declaration (`nt479.yaml`), not the line parts, which have their own tests.
"""

from __future__ import annotations

from pathlib import Path

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tests.jurisdictions.ca_nt import nt479_support as s
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_units,
)

HEADER = """\
jurisdiction: CA-NT
version: 1
valid_from_tax_year: 2025
inputs: []
outputs: []
capabilities: []
"""
OWNED_INPUTS = f"""\
form:
  name: ca-nt/nt479
inputs:
  - name: {s.LINE_21}
    required: true
"""
NT_MANIFEST = s.NT_PARTS / "manifest.yaml"


def test_the_form_is_declared_with_its_export_and_its_supply(tmp_path: Path) -> None:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "00_inputs.yaml").write_text(OWNED_INPUTS, encoding="utf-8")
    (folder / "01_nt479.yaml").write_text(s.FORM_PART.read_text(encoding="utf-8"), encoding="utf-8")
    source = YamlJurisdictionSource(
        northwest_territories_packages().roots(),
        northwest_territories_kinds(),
        northwest_territories_units(),
    )

    manifest = source.load(folder)

    (nt479,) = (form for form in manifest.forms if form.name == s.FORM_NAME)
    assert nt479.required is True
    assert nt479.title == "Form NT479: Northwest Territories Credit"
    assert tuple(nt479.exports) == (s.LINE_21,)
    assert dict(nt479.supplies) == {"ca/provincial_credits.amount": s.LINE_21}


def test_the_manifest_header_says_nt479_is_built_and_not_in_the_take_home() -> None:
    text = NT_MANIFEST.read_text(encoding="utf-8")

    assert "and is not built" not in text
    assert "ca-nt/nt479" in text
