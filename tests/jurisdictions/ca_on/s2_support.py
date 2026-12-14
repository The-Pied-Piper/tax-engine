"""Schedule ON(S2) test support: every line part of the form, which the line modules load together
because the composition refuses a declared input that no loaded step consumes."""

from __future__ import annotations

from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS

S2_PARTS = tuple(sorted(path.name for path in ONTARIO_PARTS.glob("on428_s2_*.yaml")))
