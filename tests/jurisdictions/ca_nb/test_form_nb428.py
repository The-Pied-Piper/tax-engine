"""The NB428 form declarations, loaded from the real part files beside a test header.

Form text (Form NB428, New Brunswick Tax, CRA 5004-C): line 97 "Enter this amount on line 42800 of
your return." The form is split in two with the same title: the second part (`ca-nb/nb428_tax`,
lines 34 to 97) exports line 97, the New Brunswick tax, and supplies line 97 as
`ca/provincial_tax.amount`, the name the federal T1 reads for line 42800, and exports line 83,
"Line 81 minus line 82 (if negative, enter "0")", and line 86, the low-income tax reduction. The
first part (`ca-nb/nb428`, lines 1 to 33) exports line 5, "Rate", the age amount worksheet's line 4
and the age amount claimed (line 10 before the printed maximum check), the figures the return
summary reads for the marginal tax rate, and lines 8, 12 and 33, which the second part reads. Each
export is declared as an input of the test header: this test loads only the form declarations
(`nb428.yaml`, `nb428_tax.yaml`), not the line parts, which have their own tests.
"""

from __future__ import annotations

from pathlib import Path

import tax_engine.jurisdictions.ca_nb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tests.jurisdictions.ca_nb.support import (
    new_brunswick_kinds,
    new_brunswick_packages,
    new_brunswick_units,
)

PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
LINE_8 = "ca-nb/nb428_tax_on_taxable_income_line_8"
LINE_12 = "ca-nb/nb428_spouse_net_income_line_12"
LINE_33 = "ca-nb/nb428_credits_subtotal_line_33"
LINE_5 = "ca-nb/nb428_bracket_rate_line_5"
LINE_83 = "ca-nb/nb428_line_83"
LINE_86 = "ca-nb/nb428_line_86"
LINE_97 = "ca-nb/nb428_new_brunswick_tax_line_97"
AGE_LINE_4 = "ca-nb/worksheet_nb428_age_amount_line_4"
AGE_CLAIMED = "ca-nb/nb428_age_amount_claimed_line_10"

HEADER = """\
jurisdiction: CA-NB
version: 1
valid_from_tax_year: 2025
inputs: []
outputs: []
capabilities: []
"""
# The inputs belong to the form that exports them, so they are declared in a part of that form.
FIRST_PART_INPUTS = "form:\n  name: ca-nb/nb428\ninputs:\n" + "".join(
    f"  - name: {name}\n    required: true\n"
    for name in (LINE_5, LINE_8, LINE_12, LINE_33, AGE_LINE_4, AGE_CLAIMED)
)
SECOND_PART_INPUTS = "form:\n  name: ca-nb/nb428_tax\ninputs:\n" + "".join(
    f"  - name: {name}\n    required: true\n" for name in (LINE_83, LINE_86, LINE_97)
)


def test_the_two_parts_are_declared_with_their_exports_and_supply(tmp_path: Path) -> None:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "00_inputs.yaml").write_text(FIRST_PART_INPUTS, encoding="utf-8")
    (folder / "00_inputs_tax.yaml").write_text(SECOND_PART_INPUTS, encoding="utf-8")
    for name in ("nb428.yaml", "nb428_tax.yaml"):
        (folder / f"01_{name}").write_text((PARTS / name).read_text(encoding="utf-8"), "utf-8")
    source = YamlJurisdictionSource(
        new_brunswick_packages().roots(),
        new_brunswick_kinds(),
        new_brunswick_units(),
    )

    manifest = source.load(folder)

    (first,) = (form for form in manifest.forms if form.name == "ca-nb/nb428")
    (second,) = (form for form in manifest.forms if form.name == "ca-nb/nb428_tax")
    title = "Form NB428: New Brunswick Tax and Credits"
    assert first.required is True
    assert second.required is True
    assert first.title == second.title == title
    assert tuple(first.exports) == (LINE_5, LINE_8, LINE_12, LINE_33, AGE_LINE_4, AGE_CLAIMED)
    assert dict(first.supplies) == {}
    assert tuple(second.exports) == (LINE_83, LINE_86, LINE_97)
    assert dict(second.supplies) == {"ca/provincial_tax.amount": LINE_97}
