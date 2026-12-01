"""The Yukon artifact catalog: Yukon's own kinds, named from the Yukon forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_yt import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))
