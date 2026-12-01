"""The Yukon artifact catalog: Yukon's own kinds, named from the Yukon forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_yt import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

YT428_BASIC_PERSONAL_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "yt428_basic_personal_amount_line_9", non_negative=True
)
"""Basic personal amount, YT428 line 9 and line 58040: a copy of T1 line 30000 (maximum $16,129),
read as the total of the records
`ca/t1_personal_amounts_copied_by_provinces.basic_personal_amount`."""
