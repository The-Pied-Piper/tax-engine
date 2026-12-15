"""The NU479 form declaration, loaded from the real part file beside a test header.

Form text (Form NU479, CRA 5014-TC): "Nunavut Credits". The form exports line 14, the total cost
of living tax credit (line 8 plus the single-parent supplement of line 13; lines 15 to 28, the
political contribution credit, are not built), and supplies it as `ca/provincial_credits.amount`,
the name the federal T1 reads for line 47900. Line 14 is declared as an input of the test header:
this test loads only the form declaration (`nu479.yaml`), not the line parts, which have their own
tests."""

from __future__ import annotations

from pathlib import Path

import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tests.jurisdictions.ca_nu import nu479_support as s
from tests.jurisdictions.ca_nu.support import nunavut_kinds, nunavut_packages, nunavut_units

HEADER = """\
jurisdiction: CA-NU
version: 1
valid_from_tax_year: 2025
inputs: []
outputs: []
capabilities: []
"""
OWNED_INPUTS = f"""\
form:
  name: ca-nu/nu479
inputs:
  - name: {s.LINE_14}
    required: true
"""
T1_DEDUCTIONS = (
    Path(tax_engine.jurisdictions.ca.__file__).parent
    / "forms"
    / "t1_deductions_from_net_income"
    / "t1_deductions_from_net_income.yaml"
)
NU_MANIFEST = s.NU_PARTS / "manifest.yaml"


def test_the_form_is_declared_with_its_export_and_its_supply(tmp_path: Path) -> None:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "00_inputs.yaml").write_text(OWNED_INPUTS, encoding="utf-8")
    (folder / "01_nu479.yaml").write_text(s.FORM_PART.read_text(encoding="utf-8"), encoding="utf-8")
    source = YamlJurisdictionSource(nunavut_packages().roots(), nunavut_kinds(), nunavut_units())

    manifest = source.load(folder)

    (nu479,) = (form for form in manifest.forms if form.name == s.FORM_NAME)
    assert nu479.required is True
    assert nu479.title == "Form NU479: Nunavut Credits"
    assert tuple(nu479.exports) == (s.LINE_14,)
    assert dict(nu479.supplies) == {"ca/provincial_credits.amount": s.LINE_14}


def test_the_t1_deductions_form_exports_lines_24400_25000_and_25600_for_line_2_and_4() -> None:
    declaration = yaml.safe_load(T1_DEDUCTIONS.read_text(encoding="utf-8"))

    assert {s.T1_LINE_24400, s.T1_LINE_25000, s.T1_LINE_25600} <= set(
        declaration["form"]["exports"]
    )
    assert {"ca/deductions_from_net_income", "ca/taxable_income"} <= set(
        declaration["form"]["exports"]
    )


def test_the_nunavut_manifest_header_says_nu479_is_built_and_not_in_the_take_home() -> None:
    text = NU_MANIFEST.read_text(encoding="utf-8")

    assert "NU479 (refundable) is not built" not in text
    assert "ca-nu/nu479" in text
