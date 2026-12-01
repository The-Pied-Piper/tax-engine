"""The Nunavut artifact catalog: Nunavut's own kinds, named from the Nunavut forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_nu import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

NU428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "nu428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form NU428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 5 and 7."""
