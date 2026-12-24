"""NU479 (2025) line 13's input, as the Nunavut take-home manifest part declares it.

Guide 5014-PC, "Cost of living supplement for single parents": "You have custody of a child, for at
least 50% of the time, who is under 18 years of age, or who is 18 years of age or older and is
dependent on you due to a mental or physical impairment". A caller who leaves the answer out is read
as no. The real part is loaded under a test-local header and form.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU479_CUSTODY_OF_A_CHILD,
    NU479_CUSTODY_OF_A_CHILD_CHECKED,
)
from tests.jurisdictions.ca_nu import nu479_support as s
from tests.jurisdictions.ca_nu.credits_support import HEADER
from tests.jurisdictions.ca_nu.support import (
    nunavut_kinds,
    nunavut_packages,
    nunavut_units,
)
from tests.kinds import non_negative
from tests.manifest_support import input_named, inputs_of

TITLE = (
    "Custody of a child at least 50% of the time who is under 18, or 18 or older and dependent on "
    "you due to an impairment (1 for yes, 0 for no)"
)
BASIS = (
    "Guide 5014-PC, Cost of living supplement for single parents: "
    '"You have custody of a child, for at least 50% of the time, who is under 18 years of age, or '
    "who is 18 years of age or older and is dependent on you due to a mental or physical "
    'impairment"'
)
PART = s.NU_PARTS / "nu479_line_13_input.yaml"
FORM = """\
form:
  name: ca-nu/nu479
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
    source = YamlJurisdictionSource(nunavut_packages().roots(), nunavut_kinds(), nunavut_units())
    return source.load(folder)


def test_the_part_declares_the_one_optional_input_as_printed(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path)

    assert list(inputs_of(manifest)) == [s.CUSTODY_INPUT]
    declaration = input_named(manifest, s.CUSTODY_INPUT)
    assert not declaration.required
    assert declaration.reference == "13"
    assert declaration.title == TITLE
    assert declaration.basis == BASIS


def test_a_request_that_leaves_the_answer_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), s.CUSTODY_INPUT)
    default = declaration.default_artifact(nunavut_kinds().kind(s.CUSTODY_INPUT))

    assert default is not None and default.is_blank


def test_the_answer_and_its_checked_copy_are_registered_non_negative_count_kinds() -> None:
    for identifier, expected in (
        (s.CUSTODY_INPUT, NU479_CUSTODY_OF_A_CHILD),
        (s.CUSTODY, NU479_CUSTODY_OF_A_CHILD_CHECKED),
    ):
        kind = nunavut_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, CountKind)
        assert non_negative(kind)
