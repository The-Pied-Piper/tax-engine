"""English text for the federal Canada trace lines: one renderer class per line class.

Each module renders the lines of the same-named module in `tax_engine.jurisdictions.ca.trace`; this
package imports them all, and `units` registers the English text of the units `ca` declares.
"""

from __future__ import annotations

from tax_engine.jurisdictions.ca.trace_english import (
    amount_by_count,
    amount_needing_a_figure,
    child_not_eligible_dependant,
    child_under_age,
    contribution_tier,
    contribution_tier_rate,
    figure_needed_for_amount,
    given_amount,
    maximum_taken,
    months_from_birth_month,
    months_under_age,
    tapered_amount,
    tapered_amount_rate,
    units,
)

__all__ = [
    "amount_by_count",
    "amount_needing_a_figure",
    "child_not_eligible_dependant",
    "child_under_age",
    "contribution_tier",
    "contribution_tier_rate",
    "figure_needed_for_amount",
    "given_amount",
    "maximum_taken",
    "months_from_birth_month",
    "months_under_age",
    "tapered_amount",
    "tapered_amount_rate",
    "units",
]
