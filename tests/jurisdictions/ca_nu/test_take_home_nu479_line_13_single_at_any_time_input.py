"""NU479 (2025) line 13's single at any time input, as its manifest part declares it.

Form text (Form NU479, CRA 5014-TC, and guide 5014-PC): "You can claim the supplement if you were a
single parent at any time in 2025"; "You are considered a single parent if, at any time in 2025, you
met all of the following conditions: You are not married or living in a common-law partnership, or
you are married or in a common-law partnership but you are living apart due to a breakdown in the
marriage or partnership". A caller who gives no answer is read as blank, then as 0. The input is a
count: 1 for yes, 0 or blank for no. The real part is loaded under a test-local header and form, as
the take-home header is another part.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.jurisdictions.ca_nu.catalog import (
    NU479_SINGLE_AT_ANY_TIME,
    NU479_SINGLE_AT_ANY_TIME_CHECKED,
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
    "Were you single, or living apart because of a breakdown, at any time in the tax year? "
    "(1 for yes, 0 for no)"
)
BASIS = (
    'Form NU479: "You can claim the supplement if you were a single parent at any time in 2025"; '
    'guide 5014-PC: "You are considered a single parent if, at any time in 2025, you met all of '
    "the following conditions: You are not married or living in a common-law partnership, or you "
    "are married or in a common-law partnership but you are living apart due to a breakdown in "
    'the marriage or partnership".'
)
PART = s.NU_PARTS / "nu479_line_13_single_at_any_time_input.yaml"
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

    assert list(inputs_of(manifest)) == [s.SINGLE_AT_ANY_TIME]
    declaration = input_named(manifest, s.SINGLE_AT_ANY_TIME)
    assert not declaration.required
    assert declaration.reference == "13"
    assert declaration.title == TITLE
    assert declaration.basis == BASIS


def test_a_request_that_leaves_the_answer_out_is_read_as_blank(tmp_path: Path) -> None:
    declaration = input_named(_manifest(tmp_path), s.SINGLE_AT_ANY_TIME)
    default = declaration.default_artifact(nunavut_kinds().kind(s.SINGLE_AT_ANY_TIME))

    assert default is not None and default.is_blank


def test_the_answer_and_its_checked_copy_are_registered_non_negative_count_kinds() -> None:
    for identifier, expected in (
        (s.SINGLE_AT_ANY_TIME, NU479_SINGLE_AT_ANY_TIME),
        (s.SINGLE_AT_ANY_TIME_CHECKED, NU479_SINGLE_AT_ANY_TIME_CHECKED),
    ):
        kind = nunavut_kinds().kind(identifier)

        assert kind is expected
        assert isinstance(kind, CountKind)
        assert non_negative(kind)
