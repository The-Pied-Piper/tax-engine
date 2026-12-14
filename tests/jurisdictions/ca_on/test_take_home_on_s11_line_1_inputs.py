"""Schedule ON(S11) (2025) line 1's input, as the Ontario take-home manifest part declares it.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Line 1: Enter your unused Ontario tuition and
education amounts from your 2024 notice of assessment or reassessment." A caller who gives none has
no unused amount, so a request that leaves the line out is read as 0, not blank.
"""

from __future__ import annotations

from decimal import Decimal

from tax_engine.registrations import artifact_kinds
from tests.manifest_support import input_named, real_manifest

D = Decimal
LINE_1 = "ca-on/on_s11_unused_amounts_line_1"
PRINTED_BASIS = (
    "Line 1: Enter your unused Ontario tuition and education amounts from your 2024 notice of "
    "assessment or reassessment."
)


def test_a_request_that_leaves_out_line_1_is_read_as_zero() -> None:
    kinds = artifact_kinds()
    declaration = input_named(real_manifest("CA-ON"), LINE_1)
    default = declaration.default_artifact(kinds.kind(LINE_1))
    assert not declaration.required
    assert declaration.basis == PRINTED_BASIS
    assert default is not None and not default.is_blank
    assert default.value == D("0")
